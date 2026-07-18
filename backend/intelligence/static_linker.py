"""
static_linker.py — MODULE 6: Static Knowledge Linking

Connects each article to related static/background concepts a student
should revise, based on the syllabus topics already matched in Module 5.
"""

import json
import logging
from pathlib import Path


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("static_linker")

BASE_DIR = Path(__file__).resolve().parent.parent.parent
CONCEPT_MAP_PATH = BASE_DIR / "data" / "concept_maps" / "static_concepts.json"

_concept_map = None

def _load_concept_map() -> dict:
    global _concept_map
    if _concept_map is None:
        with open(CONCEPT_MAP_PATH, "r", encoding="utf-8") as f:
            _concept_map = json.load(f)
    return _concept_map


def _extract_topic_keyword(syllabus_topic: str) -> str:
    """
    Syllabus topics look like 'Economy > Banking' or 'Geography (general)'.
    Extracts just the topic name portion to match against concept map keys.
    """
    if ">" in syllabus_topic:
        return syllabus_topic.split(">")[-1].strip()
    return syllabus_topic.replace("(general)", "").strip()


def get_revision_package(syllabus_topics: list, max_concepts: int = 6) -> list:
    """
    Given an article's matched syllabus topics, returns a "revision
    package" of related static concepts — each with its definition,
    key facts, and related concepts, matching the doc's example format.
    """
    concept_map = _load_concept_map()
    package = []
    seen_concepts = set()

    for syllabus_topic in syllabus_topics:
        keyword = _extract_topic_keyword(syllabus_topic)

        # Direct match against concept map keys (case-insensitive)
        matched_key = None
        # Match against concept map keys — check exact match first, then
        # fall back to partial match (handles cases like syllabus keyword
        # "Awards" needing to match concept map key "Awards and Honours",
        # or "AI" matching "AI (Artificial Intelligence)")
        matched_key = None
        keyword_lower = keyword.lower()

        for concept_key in concept_map:
            if concept_key.lower() == keyword_lower:
                matched_key = concept_key
                break

        if not matched_key:
            for concept_key in concept_map:
                concept_key_lower = concept_key.lower()
                if keyword_lower in concept_key_lower or concept_key_lower in keyword_lower:
                    matched_key = concept_key
                    break

        if matched_key and matched_key not in seen_concepts:
            concept_data = concept_map[matched_key]
            package.append({
                "concept": matched_key,
                "definition": concept_data["definition"],
                "key_facts": concept_data["key_facts"],
                "related_concepts": concept_data["related_concepts"],
            })
            seen_concepts.add(matched_key)

        if len(package) >= max_concepts:
            break

    return package
from sqlalchemy.orm import Session
from backend.database.connection import SessionLocal
from backend.database.models import Article


def run_static_linking_pipeline() -> dict:
    """
    Runs get_revision_package() for every scored article (Module 5 done)
    that hasn't been linked yet, saving the result into a new
    revision_package column.
    """
    logger.info("=== Starting static knowledge linking cycle ===")
    db: Session = SessionLocal()
    summary = {"processed": 0, "linked": 0, "no_matches": 0}

    try:
        articles = (
            db.query(Article)
            .filter(Article.ssc_score != None)  # noqa: E711 — Module 5 done
            .filter(Article.revision_package_linked == False)  # noqa: E712
            .all()
        )
        summary["processed"] = len(articles)

        for article in articles:
            package = get_revision_package(article.syllabus_topics or [])
            article.revision_package = package
            article.revision_package_linked = True

            if package:
                summary["linked"] += 1
            else:
                summary["no_matches"] += 1

            db.commit()

    finally:
        db.close()

    logger.info(f"=== Static linking cycle complete: {summary} ===")
    return summary


if __name__ == "__main__":
    run_static_linking_pipeline()