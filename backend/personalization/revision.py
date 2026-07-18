"""
revision.py — MODULE 11: Revision Engine (Spaced Repetition)

Schedules revision reminders at increasing intervals after a student
reads an article, and provides today's revision task list.
"""

import logging
from datetime import date, timedelta
from sqlalchemy.orm import Session
from backend.database.connection import SessionLocal
from backend.database.models import Article, User, ReadHistory, RevisionSchedule

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("revision")

# Standard spaced repetition intervals, in days after the previous revision
REVISION_INTERVALS = [1, 3, 7, 21]


def mark_article_read(user_id: int, article_id: int):
    """
    Records that a student read this article, and schedules their
    revisions using spaced repetition — adjusted by the article's
    importance level and how close the student's exam date is.
    """
    db: Session = SessionLocal()
    try:
        article = db.query(Article).filter(Article.id == article_id).first()
        user = db.query(User).filter(User.id == user_id).first()

        if not article or not user:
            logger.warning(f"Article or user not found (article={article_id}, user={user_id})")
            return

        read_record = ReadHistory(user_id=user_id, article_id=article_id)
        db.add(read_record)

        intervals = _get_adjusted_intervals(article.importance_level, user.exam_date)

        current_date = date.today()
        for revision_number, interval_days in enumerate(intervals, start=1):
            current_date = current_date + timedelta(days=interval_days)
            db.add(RevisionSchedule(
                user_id=user_id,
                article_id=article_id,
                scheduled_date=current_date,
                revision_number=revision_number,
                completed=False,
            ))

        db.commit()
        logger.info(f"Scheduled {len(intervals)} revisions for user={user_id}, article={article_id}")

    finally:
        db.close()


def _get_adjusted_intervals(importance_level: str, exam_date) -> list:
    """
    Adjusts the base spaced-repetition intervals based on:
    - Importance: Critical/High articles get MORE revisions (denser schedule)
    - Days remaining to exam: intervals compress as the exam approaches,
      so revision doesn't schedule a review AFTER the exam has passed
    """
    if importance_level in ("Critical", "High"):
        base_intervals = [1, 3, 7, 14, 21]  # 5 revisions instead of 4
    else:
        base_intervals = REVISION_INTERVALS  # standard 4

    if not exam_date:
        return base_intervals

    days_to_exam = (exam_date - date.today()).days

    if days_to_exam <= 0:
        return []  # exam already passed, no point scheduling revisions

    # Compress intervals proportionally if the full schedule would
    # extend past the exam date
    total_span = sum(base_intervals)
    if total_span > days_to_exam:
        compression_ratio = days_to_exam / total_span
        compressed = [max(1, round(i * compression_ratio)) for i in base_intervals]
        return compressed

    return base_intervals

def get_todays_revisions(user_id: int) -> list:
    """
    Returns all of a student's revision tasks scheduled for today
    that haven't been completed yet.
    """
    db: Session = SessionLocal()
    try:
        tasks = (
            db.query(RevisionSchedule)
            .filter(RevisionSchedule.user_id == user_id)
            .filter(RevisionSchedule.scheduled_date == date.today())
            .filter(RevisionSchedule.completed == False)  # noqa: E712
            .all()
        )

        results = []
        for task in tasks:
            article = db.query(Article).filter(Article.id == task.article_id).first()
            if article:
                results.append({
                    "article_id": article.id,
                    "title": article.title,
                    "revision_number": task.revision_number,
                    "importance_level": article.importance_level,
                })

        return results

    finally:
        db.close()


def mark_revision_complete(user_id: int, article_id: int, revision_number: int):
    """Marks a specific revision task as done."""
    db: Session = SessionLocal()
    try:
        task = (
            db.query(RevisionSchedule)
            .filter(RevisionSchedule.user_id == user_id)
            .filter(RevisionSchedule.article_id == article_id)
            .filter(RevisionSchedule.revision_number == revision_number)
            .first()
        )
        if task:
            task.completed = True
            db.commit()
            logger.info(f"Marked revision #{revision_number} complete for article={article_id}")
    finally:
        db.close()