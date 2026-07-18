"""
exam_engine.py — MODULE 5: Exam Intelligence Engine

Scores every article per-exam (SSC CGL, IBPS PO, UPSC CSE), assigns an
importance level, generates human-readable reasoning, and maps articles
to specific syllabus topics.
"""
from datetime import date

# Source authority — official government sources are more exam-relevant
# than general news outlets, since PIB/RBI releases are often the DIRECT
# source of exam questions (official notifications, policy announcements)
SOURCE_AUTHORITY_SCORES = {
    "PIB": 10,
    "RBI": 10,
    "The Hindu": 7,
    "Indian Express": 6,
}

# Domain weighting — how much syllabus-topic-matches should count for
# each exam, since some exams care more about certain domains than others
DOMAIN_WEIGHTS = {
    "SSC CGL": {"Economy": 1.0, "Polity": 1.0, "default": 1.0},
    "IBPS PO": {"General / Economy / Banking Awareness": 1.5, "default": 0.7},
    "UPSC CSE": {"Economy": 1.2, "Polity": 1.2, "Ethics": 1.3, "default": 1.0},
}


def calculate_recency_score(published_date) -> float:
    """
    Returns a 0-1 score based on how recent the article is. Today's
    news scores highest; anything older than 30 days scores near 0.
    """
    if not published_date:
        return 0.5  # neutral score if date is missing, rather than penalizing unfairly

    days_old = (date.today() - published_date).days
    if days_old <= 0:
        return 1.0
    if days_old >= 30:
        return 0.1
    return 1.0 - (days_old / 30) * 0.9


def calculate_exam_score(exam_name: str, source: str, published_date, matched_topics: list) -> float:
    """
    Combines syllabus matches, source authority, recency, and domain
    weighting into a single 0-10 relevance score for one exam.
    """
    if not matched_topics:
        return 0.0  # no syllabus overlap = not relevant, regardless of other factors

    # Syllabus match component: more matched topics = higher base score,
    # but with diminishing returns (capped scaling, not linear forever)
    syllabus_component = min(len(matched_topics) * 2, 6)  # up to 6 points from matches

    # Apply domain weighting based on which sections were matched
    weights = DOMAIN_WEIGHTS.get(exam_name, {})
    domain_multiplier = 1.0
    for topic_string in matched_topics:
        section_name = topic_string.split(" > ")[0]
        if section_name in weights:
            domain_multiplier = max(domain_multiplier, weights[section_name])
    syllabus_component *= domain_multiplier

    # Source authority component: up to 2 points
    authority_component = SOURCE_AUTHORITY_SCORES.get(source, 5) / 10 * 2

    # Recency component: up to 2 points
    recency_component = calculate_recency_score(published_date) * 2

    total = syllabus_component + authority_component + recency_component
    return round(min(total, 10.0), 1)  # cap at 10

def score_to_importance(score: float) -> str:
    """Converts a 0-10 numeric score into a Critical/High/Medium/Low label."""
    if score >= 8:
        return "Critical"
    elif score >= 6:
        return "High"
    elif score >= 3:
        return "Medium"
    else:
        return "Low"


def generate_explanation(exam_name: str, source: str, matched_topics: list, score: float) -> str:
    """
    Generates human-readable reasoning for why this article matters
    (or doesn't) for a given exam — matching the format shown in the
    project doc's Module 5 example.
    """
    importance = score_to_importance(score)

    if not matched_topics:
        return f"{exam_name} Importance: {importance}\n\nNot relevant — no syllabus topics matched for this exam."

    lines = [f"{exam_name} Importance: {importance.upper()}", "", "Reasons:"]

    for topic in matched_topics:
        lines.append(f"- Covers syllabus topic: {topic}")

    if source in ("PIB", "RBI"):
        lines.append(f"- Official {source} release — highest source authority")

    lines.append(f"- Overall relevance score: {score}/10")

    return "\n".join(lines)
import json
import re
import logging
from pathlib import Path
from backend.pipeline.cleaner import ORG_NORMALIZATION_MAP

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("exam_engine")

BASE_DIR = Path(__file__).resolve().parent.parent.parent
SYLLABUS_DIR = BASE_DIR / "data" / "syllabus"

SYLLABUS_FILES = {
    "SSC CGL": "ssc_cgl_syllabus.json",
    "IBPS PO": "ibps_po_syllabus.json",
    "UPSC CSE": "upsc_cse_syllabus.json",
}

_syllabus_cache = {}

def _load_syllabus(exam_name: str) -> dict:
    """Loads and caches a syllabus JSON file (loaded once, reused across calls)."""
    if exam_name not in _syllabus_cache:
        path = SYLLABUS_DIR / SYLLABUS_FILES[exam_name]
        with open(path, "r", encoding="utf-8") as f:
            _syllabus_cache[exam_name] = json.load(f)
    return _syllabus_cache[exam_name]


def map_syllabus_topics(exam_name: str, subjects: list, entities: dict) -> list:
    """
    Finds which syllabus topics (for a given exam) this article touches,
    by checking if the article's subjects (Module 4) or extracted
    entities (Module 3) match any topic name in that exam's syllabus.

    Returns a list of "Section > Topic" strings, e.g. "Economy > Banking".
    """
    syllabus = _load_syllabus(exam_name)

    # Gather everything we know about this article into one lowercase set,
    # so we can check for topic-name matches against it
    article_terms = set()
    for subject in subjects:
        article_terms.add(subject.lower())
    for category, items in entities.items():
        for item in items:
            item_lower = item.lower()
            article_terms.add(item_lower)

            # Also add the reverse mapping, so "Reserve Bank of India"
            # also registers as "rbi" and vice versa — reusing the same
            # normalization map from Module 2's cleaner.py
            for abbrev, full_name in ORG_NORMALIZATION_MAP.items():
                if item_lower == full_name.lower():
                    article_terms.add(abbrev)
                elif item_lower == abbrev:
                    article_terms.add(full_name.lower())

    matched_topics = []
    for section_name, section_data in syllabus["sections"].items():
        section_lower = section_name.lower()

        # Layer 1: does the article's subject/entities match the SECTION
        # name itself? (e.g. Module 4 subject "Economy and Finance"
        # should count toward the "Economy" section, even with no
        # specific topic like "Banking" or "GDP" mentioned verbatim)
        # Words too generic to signal real topical relevance on their own —
        # they cause false matches (e.g. "General" matching "Solicitor
        # General", an unrelated legal title, not the Economy section)
        SECTION_STOPWORDS = {"general", "awareness", "current", "affairs", "and", "the", "for", "of"}

        section_keywords = [
            w for w in section_lower.replace("/", " ").split()
            if w not in SECTION_STOPWORDS and len(w) > 3
        ]

        section_matched = any(
            re.search(r"\b" + re.escape(kw) + r"\b", term)
            for term in article_terms for kw in section_keywords
        )

        topic_level_matches = []
        for topic in section_data["topics"]:
            topic_lower = topic.lower()
            pattern = r"\b" + re.escape(topic_lower) + r"\b"
            if any(re.search(pattern, term) for term in article_terms):
                topic_level_matches.append(f"{section_name} > {topic}")

        if topic_level_matches:
            # Specific topic matches are always the most valuable — use these
            matched_topics.extend(topic_level_matches)
        elif section_matched:
            # No specific topic hit, but the general section is relevant —
            # record it as a broader, section-level match
            matched_topics.append(f"{section_name} (general)")

    return matched_topics

from sqlalchemy.orm import Session
from backend.database.connection import SessionLocal
from backend.database.models import Article

EXAM_SCORE_COLUMNS = {
    "SSC CGL": "ssc_score",
    "IBPS PO": "ibps_score",
    "UPSC CSE": "upsc_score",
}


def run_exam_intelligence_pipeline() -> dict:
    """
    Scores every classified article against all 3 exams, and saves:
    - per-exam numeric scores (ssc_score, ibps_score, upsc_score)
    - overall importance_level + explainability, based on whichever
      exam scored this article HIGHEST (its most relevant use case)
    - syllabus_topics: the union of matched topics across all 3 exams
    """
    logger.info("=== Starting exam intelligence scoring cycle ===")
    db: Session = SessionLocal()
    summary = {"processed": 0, "scored": 0}

    try:
        articles = (
            db.query(Article)
            .filter(Article.subjects_classified == True)  # noqa: E712
            .filter(Article.ssc_score == None)  # noqa: E711 — not yet scored
            .all()
        )
        summary["processed"] = len(articles)

        for article in articles:
            best_score = -1
            best_exam = None
            best_topics = []
            all_topics = set()

            for exam_name in ["SSC CGL", "IBPS PO", "UPSC CSE"]:
                topics = map_syllabus_topics(exam_name, article.subjects, article.entities)
                score = calculate_exam_score(exam_name, article.source, article.published_date, topics)

                setattr(article, EXAM_SCORE_COLUMNS[exam_name], score)
                all_topics.update(topics)

                if score > best_score:
                    best_score = score
                    best_exam = exam_name
                    best_topics = topics

            article.importance_level = score_to_importance(best_score)
            article.explainability = generate_explanation(best_exam, article.source, best_topics, best_score)
            article.syllabus_topics = list(all_topics)

            summary["scored"] += 1
            db.commit()

    finally:
        db.close()

    logger.info(f"=== Exam intelligence scoring complete: {summary} ===")
    return summary


if __name__ == "__main__":
    run_exam_intelligence_pipeline()