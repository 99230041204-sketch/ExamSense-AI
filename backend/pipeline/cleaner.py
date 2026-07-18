import re
import logging
from backend.config import settings
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
DUPLICATE_SIMILARITY_THRESHOLD = 0.65  # tune this later if needed
from sqlalchemy.orm import Session
from backend.database.connection import SessionLocal
from backend.database.models import Article


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("cleaner")


def clean_text(text: str) -> str:
    """Removes extra whitespace, stray newlines, and non-printable junk characters."""
    if not text:
        return ""

    # Collapse multiple spaces/newlines/tabs into a single space
    text = re.sub(r"\s+", " ", text)

    # Remove non-printable/control characters (keeps normal punctuation, Hindi/English text)
    text = "".join(ch for ch in text if ch.isprintable())

    return text.strip()

def is_long_enough(body: str) -> bool:
    """Returns True if the article body meets the minimum word count."""
    word_count = len(body.split())
    return word_count >= settings.MIN_ARTICLE_WORDS

# Loaded once, reused across calls — loading this model is slow (~1-2 sec),
# so we don't want to reload it every function call.
_embedding_model = None

def _get_model():
    global _embedding_model
    if _embedding_model is None:
        logger.info("Loading Sentence-BERT model (first call only)...")
        _embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
    return _embedding_model

def _extract_numbers(text: str) -> set:
    """Pulls out all numeric tokens from a string, e.g. '25', '2026', '7145.14'."""
    return set(re.findall(r"\d+\.?\d*", text))


def find_near_duplicates(articles: list[dict], threshold: float = 0.65) -> list[int]:
    """
    Flags near-duplicate articles using BOTH semantic similarity AND
    shared numeric figures. Requiring both avoids false positives like
    'cuts rate by 25' vs 'hikes rate by 50' — structurally similar
    sentences, but factually opposite, semantic similarity alone can't
    tell them apart.
    """
    if len(articles) < 2:
        return []

    titles = [a["title"] for a in articles]
    model = _get_model()
    embeddings = model.encode(titles)
    similarity_matrix = cosine_similarity(embeddings)

    duplicate_indexes = []
    seen = set()

    for i in range(len(titles)):
        if i in seen:
            continue
        for j in range(i + 1, len(titles)):
            if j in seen:
                continue

            semantically_similar = similarity_matrix[i][j] >= threshold

            numbers_i = _extract_numbers(titles[i])
            numbers_j = _extract_numbers(titles[j])
            # If neither title has numbers, don't require a match (e.g. "ISRO launches satellite")
            numbers_compatible = (
                not numbers_i and not numbers_j
            ) or bool(numbers_i & numbers_j)  # at least one shared number

            if semantically_similar and numbers_compatible:
                duplicate_indexes.append(j)
                seen.add(j)

    return duplicate_indexes

# Deliberately narrow — we want to catch clear junk, not risk false positives
# on legitimate policy/analysis content. "Opinion" and "editorial" are NOT
# blacklisted here on purpose, since UPSC values editorial analysis.
BLACKLIST_KEYWORDS = [
    "box office", "movie review", "trailer launch", "celebrity",
    "cricket score", "match highlights", "ipl auction", "bollywood",
    "horoscope", "web series review",
]


def is_relevant_content(title: str, body: str) -> bool:
    """Returns False if the article matches known junk categories (entertainment/sports gossip)."""
    combined = (title + " " + body).lower()
    for keyword in BLACKLIST_KEYWORDS:
        if keyword in combined:
            return False
    return True

# Maps common abbreviations/variants -> canonical full name.
# This list grows over time as you encounter more organizations in real articles.
ORG_NORMALIZATION_MAP = {
    "rbi": "Reserve Bank of India",
    "reserve bank of india": "Reserve Bank of India",
    "isro": "Indian Space Research Organisation",
    "sebi": "Securities and Exchange Board of India",
    "pib": "Press Information Bureau",
    "moef": "Ministry of Environment, Forest and Climate Change",
    "mha": "Ministry of Home Affairs",
    "nabard": "National Bank for Agriculture and Rural Development",
}


def normalize_organizations(text: str) -> str:
    """
    Replaces known organization abbreviations/variants with their canonical
    full name, using whole-word matching (so 'RBI' doesn't wrongly match
    inside an unrelated word).
    """
    for variant, canonical in ORG_NORMALIZATION_MAP.items():
        # \b = word boundary, so we match "RBI" as a whole word only,
        # not as a substring inside some other word
        pattern = r"\b" + re.escape(variant) + r"\b"
        text = re.sub(pattern, canonical, text, flags=re.IGNORECASE)
    return text

def run_cleaning_pipeline() -> dict:
    """
    Pulls all uncleaned articles from the DB and runs them through the
    full cleaning pipeline: text cleanup, length filter, junk filter,
    org normalization, then near-duplicate detection across the batch.
    """
    logger.info("=== Starting data cleaning cycle ===")
    db: Session = SessionLocal()
    summary = {"processed": 0, "removed_short": 0, "removed_junk": 0, "removed_duplicate": 0, "cleaned": 0}

    try:
        raw_articles = db.query(Article).filter(Article.cleaned == False).all()  # noqa: E712
        summary["processed"] = len(raw_articles)

        survivors = []  # articles that pass individual checks, before dedup

        for article in raw_articles:
            # Stage 1: text cleanup
            article.title = clean_text(article.title)
            article.body = clean_text(article.body)

            # Stage 2: length filter
            if not is_long_enough(article.body):
                summary["removed_short"] += 1
                db.delete(article)
                continue

            # Stage 4: junk filter
            if not is_relevant_content(article.title, article.body):
                summary["removed_junk"] += 1
                db.delete(article)
                continue

            # Stage 5: normalize organizations in the body text
            article.body = normalize_organizations(article.body)
            article.title = normalize_organizations(article.title)

            survivors.append(article)

        # Stage 3: near-duplicate detection across the whole surviving batch
        if survivors:
            article_dicts = [{"title": a.title} for a in survivors]
            duplicate_indexes = find_near_duplicates(article_dicts)

            for idx in duplicate_indexes:
                summary["removed_duplicate"] += 1
                db.delete(survivors[idx])
                survivors[idx] = None  # mark so we skip it below

        # Whatever's left gets marked cleaned
        for a in survivors:
            if a is not None:
                a.cleaned = True
                summary["cleaned"] += 1

        db.commit()

    finally:
        db.close()

    logger.info(f"=== Cleaning cycle complete: {summary} ===")
    return summary


if __name__ == "__main__":
    run_cleaning_pipeline()