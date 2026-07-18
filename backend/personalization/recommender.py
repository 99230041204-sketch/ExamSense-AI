"""
recommender.py — MODULE 10: Personalization & Recommendation Engine

Filters and ranks articles for a specific student, based on their
target exam, weak subjects, and reading history.
"""

import logging
from sqlalchemy.orm import Session
from backend.database.connection import SessionLocal
from backend.database.models import Article, User, ReadHistory

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("recommender")

EXAM_SCORE_COLUMNS = {
    "SSC CGL": "ssc_score",
    "IBPS PO": "ibps_score",
    "UPSC CSE": "upsc_score",
}

MIN_RELEVANCE_SCORE = 6.0
DAILY_FEED_SIZE = 10
WEAK_SUBJECT_BOOST = 2.0  # added to score if article covers a weak subject


def get_daily_feed(user_id: int, feed_size: int = DAILY_FEED_SIZE) -> list:
    """
    Returns a personalized, ranked list of articles for this student:
    filtered to their target exam, boosted for weak subjects, excluding
    already-read articles, sorted by adjusted relevance score.
    """
    db: Session = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            logger.warning(f"User {user_id} not found")
            return []

        score_column_name = EXAM_SCORE_COLUMNS.get(user.target_exam)
        if not score_column_name:
            logger.warning(f"Unknown target exam '{user.target_exam}' for user {user_id}")
            return []

        score_column = getattr(Article, score_column_name)

        # Get already-read article IDs for this user
        read_ids = {r.article_id for r in db.query(ReadHistory).filter(ReadHistory.user_id == user_id).all()}

        # Base filter: relevant to their exam, not already read
        candidates = (
            db.query(Article)
            .filter(score_column > MIN_RELEVANCE_SCORE)
            .filter(~Article.id.in_(read_ids) if read_ids else True)
            .all()
        )

        # Score each candidate: base exam score + weak-subject boost
        scored_candidates = []
        weak_subjects = set(user.weak_subjects or [])

        for article in candidates:
            base_score = getattr(article, score_column_name) or 0
            article_subjects = set(article.subjects or [])

            boost = WEAK_SUBJECT_BOOST if (article_subjects & weak_subjects) else 0
            adjusted_score = base_score + boost

            scored_candidates.append((adjusted_score, article))

        # Sort by adjusted score, descending, take top N
        # Sort by adjusted score, descending
        scored_candidates.sort(key=lambda x: x[0], reverse=True)

        # Enforce diversity: no more than 40% of the feed from the same
        # single subject, even if that subject dominates the top-ranked
        # candidates — prevents a feed of 10 near-identical RBI notices
        max_per_subject = max(2, feed_size // 2)
        subject_counts = {}
        top_articles = []

        for score, article in scored_candidates:
            primary_subject = (article.subjects or ["Uncategorized"])[0]
            count = subject_counts.get(primary_subject, 0)

            if count >= max_per_subject:
                continue  # skip, this subject is already well-represented

            subject_counts[primary_subject] = count + 1
            top_articles.append((score, article))

            if len(top_articles) >= feed_size:
                break

        return [
            {
                "id": a.id,
                "title": a.title,
                "source": a.source,
                "importance_level": a.importance_level,
                "relevance_score": getattr(a, score_column_name),
                "adjusted_score": round(score, 1),
                "subjects": a.subjects,
                "matched_weak_subject": bool(set(a.subjects or []) & weak_subjects),
            }
            for score, a in top_articles
        ]

    finally:
        db.close()


if __name__ == "__main__":
    feed = get_daily_feed(user_id=1)
    for item in feed:
        weak_flag = " [WEAK SUBJECT BOOST]" if item["matched_weak_subject"] else ""
        print(f"[{item['adjusted_score']}] {item['title'][:60]}{weak_flag}")