import logging
import spacy

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("extractor")
from spacy.matcher import PhraseMatcher

import re



def extract_indian_money(text: str) -> list:
    """
    Catches Indian-style currency phrasing spaCy's default model misses,
    e.g. '50000 crore rupees', '₹34,000 crore', '2.5 lakh crore'.
    """
    pattern = r"(?:₹\s?)?[\d,]+(?:\.\d+)?\s*(?:crore|lakh|lakhs|crores)(?:\s*rupees)?"
    matches = re.findall(pattern, text, flags=re.IGNORECASE)
    return matches
# Seed list — grows over time as you encounter more terms in real articles.
# Organized by category so we can tag matches with the right bucket.
CUSTOM_ENTITY_TERMS = {
    "financial_terms": [
        "Repo Rate", "Reverse Repo Rate", "CRR", "SLR", "GDP", "Inflation",
        "Fiscal Deficit", "Monetary Policy", "Current Account Deficit",
        "Cash Reserve Ratio", "Statutory Liquidity Ratio",
    ],
    "schemes": [
        "PM Kisan", "Ayushman Bharat", "MGNREGA", "Jan Dhan Yojana",
        "Digital India", "Make in India", "Swachh Bharat",
    ],
    "acts_policies": [
        "CAA", "NEP 2020", "National Education Policy",
        "Citizenship Amendment Act", "RTI Act", "Right to Information Act",
    ],
}

_matcher = None

def _get_matcher(nlp):
    global _matcher
    if _matcher is None:
        _matcher = PhraseMatcher(nlp.vocab, attr="LOWER")  # case-insensitive matching
        for category, terms in CUSTOM_ENTITY_TERMS.items():
            patterns = [nlp.make_doc(term) for term in terms]
            _matcher.add(category, patterns)
    return _matcher


def extract_custom_entities(text: str) -> dict:
    """
    Finds India-specific entities spaCy's default model doesn't know:
    financial terms, government schemes, acts/policies. Uses exact
    phrase matching (not ML) against a known term list.
    """
    nlp = _get_nlp()
    matcher = _get_matcher(nlp)
    doc = nlp(text)

    entities = {"financial_terms": [], "schemes": [], "acts_policies": []}

    matches = matcher(doc)
    for match_id, start, end in matches:
        category = nlp.vocab.strings[match_id]  # gets back "financial_terms" etc.
        matched_text = doc[start:end].text
        entities[category].append(matched_text)

    return entities
# Loaded once, reused across calls — same lazy-loading pattern as our
# Sentence-BERT model in cleaner.py (loading a model is slow, ~1-2 sec)
_nlp = None

def _get_nlp():
    global _nlp
    if _nlp is None:
        logger.info("Loading spaCy model (first call only)...")
        _nlp = spacy.load("en_core_web_sm")
    return _nlp


def extract_default_entities(text: str) -> dict:
    """
    Runs spaCy's built-in NER on the text. Returns entities grouped by
    type. This catches people, places, organizations, dates, money —
    but NOT India-specific categories like schemes or financial terms
    (that's a separate custom layer, built next).
    """
    nlp = _get_nlp()
    doc = nlp(text)

    entities = {
        "people": [],
        "organizations": [],
        "places": [],
        "dates": [],
        "money": [],
    }

    label_map = {
        "PERSON": "people",
        "ORG": "organizations",
        "GPE": "places",
        "DATE": "dates",
        "MONEY": "money",
    }

    for ent in doc.ents:
        bucket = label_map.get(ent.label_)
        if bucket is not None:
            # Skip percentage phrases mislabeled as MONEY by spaCy
            if bucket == "money" and "per cent" in ent.text.lower():
                continue
            entities[bucket].append(ent.text)

    return entities

def extract_entities(text: str) -> dict:
    default_entities = extract_default_entities(text)
    custom_entities = extract_custom_entities(text)
    default_entities["money"] = default_entities["money"] + extract_indian_money(text)

    custom_matched_texts = set()
    for items in custom_entities.values():
        for item in items:
            custom_matched_texts.add(item.lower())

    for category, items in default_entities.items():
        default_entities[category] = [
            item for item in items if item.lower() not in custom_matched_texts
        ]

    combined = {**default_entities, **custom_entities}

    # Deduplicate each category while preserving order of first appearance
    for category in combined:
        seen = set()
        deduped = []
        for item in combined[category]:
            key = item.lower().strip()
            if key not in seen:
                seen.add(key)
                deduped.append(item)
        combined[category] = deduped

    return combined

from sqlalchemy.orm import Session
from backend.database.connection import SessionLocal
from backend.database.models import Article


def run_extraction_pipeline() -> dict:
    """
    Pulls all cleaned articles that haven't had entities extracted yet,
    runs them through extract_entities(), and saves the result into
    Article.entities (a JSON column).

    We reuse the 'cleaned' flag's sibling logic: an article is ready for
    extraction once it's cleaned (Module 2 done), and we track whether
    extraction has run by checking if `entities` is still empty.
    """
    logger.info("=== Starting entity extraction cycle ===")
    db: Session = SessionLocal()
    summary = {"processed": 0, "extracted": 0}

    try:
        # Only process articles that are cleaned AND don't have entities yet
        articles = (
            db.query(Article)
            .filter(Article.cleaned == True)  # noqa: E712
            .filter(Article.entities_extracted == False)   # noqa: E711
            .all()
        )
        summary["processed"] = len(articles)

        for article in articles:
            entities = extract_entities(article.body)
            article.entities = entities
            article.entities_extracted = True
            summary["extracted"] += 1

        db.commit()

    finally:
        db.close()

    logger.info(f"=== Extraction cycle complete: {summary} ===")
    return summary


if __name__ == "__main__":
    run_extraction_pipeline()