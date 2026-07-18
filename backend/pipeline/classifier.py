"""
classifier.py — MODULE 4: Topic Classification (zero-shot approach)

Uses a pretrained zero-shot classification model to tag articles with
subject categories WITHOUT needing manually labeled training data first.
Trades some accuracy for massive reduction in manual effort — a
reasonable starting point, upgradeable later to a fine-tuned model
once/if more labeled data accumulates.
"""

import logging
from transformers import pipeline
from sqlalchemy.orm import Session
from backend.database.connection import SessionLocal
from backend.database.models import Article

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("classifier")

SUBJECT_CATEGORIES = [
    "Economy and Finance",
    "Banking and Monetary Policy",
    "Polity and Governance",
    "History and Culture",
    "Geography and Environment",
    "Science and Technology",
    "Defence and Security",
    "Sports",
    "Awards and Honours",
    "International Relations",
    "Government Schemes",
    "Environment and Ecology",
]

_classifier = None

def _get_classifier():
    global _classifier
    if _classifier is None:
        logger.info("Loading zero-shot classification model (first call only, may take a minute)...")
        _classifier = pipeline(
            "zero-shot-classification",
            model="valhalla/distilbart-mnli-12-3",
        )
        # Run one throwaway classification now, forcing full model
        # initialization to complete before we return control — avoids
        # classifying real articles against a partially-loaded model
        _classifier("test", ["test category"])
        logger.info("Model fully loaded and verified.")
    return _classifier


def classify_article(title: str, body: str, top_n: int = 3, min_score: float = 0.15) -> list:
    classifier = _get_classifier()
    text = f"{title}. {body}"[:200]
    result = classifier(text, SUBJECT_CATEGORIES, multi_label=True)

    top_matches = list(zip(result["labels"], result["scores"]))[:top_n]
    if not top_matches:
        return []

    top_label, top_score = top_matches[0]

    # Always keep the top pick if it's genuinely a clear leader over 2nd
    # place, even if its absolute score is below min_score — a weak but
    # distinct leader beats returning zero categories.
    second_score = top_matches[1][1] if len(top_matches) > 1 else 0
    labels = [top_label] if top_score > second_score * 1.5 else []

    # Then add any additional labels that clear the normal bar
    for label, score in top_matches[1:]:
        if score >= min_score and score >= top_score * 0.5 and label not in labels:
            labels.append(label)

    # Fallback: if even the "clear leader" check failed, but top_score
    # still clears min_score, include it anyway
    if not labels and top_score >= min_score:
        labels = [top_label]

    return labels


def run_classification_pipeline(limit: int = None) -> dict:
    """
    Classifies all cleaned articles that haven't been auto-classified yet.
    `limit` lets you do a small test batch first before running on everything.
    """
    logger.info("=== Starting topic classification cycle ===")
    db: Session = SessionLocal()
    summary = {"processed": 0, "classified": 0}

    try:
        query = (
            db.query(Article)
            .filter(Article.cleaned == True)  # noqa: E712
            .filter(Article.subjects_classified == False)  # noqa: E712
        )
        if limit:
            query = query.limit(limit)

        articles = query.all()
        summary["processed"] = len(articles)

        for i, article in enumerate(articles, start=1):
            labels = classify_article(article.title, article.body)
            article.subjects = labels
            article.subjects_classified = True
            summary["classified"] += 1
            db.commit()  # incremental save, same lesson as every other module today

            logger.info(f"[{i}/{len(articles)}] {article.title[:50]} -> {labels}")

    finally:
        db.close()

    logger.info(f"=== Classification cycle complete: {summary} ===")
    return summary


if __name__ == "__main__":
    run_classification_pipeline()