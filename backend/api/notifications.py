"""
notifications.py — In-app notification center. Generates notifications
for Critical-importance feed articles and due revisions, and serves
them to the frontend.
"""

from fastapi import APIRouter
from backend.database.connection import SessionLocal
from backend.database.models import Notification, Article, User
from backend.personalization.recommender import get_daily_feed
from backend.personalization.revision import get_todays_revisions

router = APIRouter(prefix="/api", tags=["notifications"])


def generate_notifications_for_user(user_id: int):
    """Creates notifications for new Critical articles and due revisions,
    avoiding duplicates for the same article/day."""
    db = SessionLocal()

    feed = get_daily_feed(user_id)
    for item in feed:
        if item["importance_level"] == "Critical":
            existing = (
                db.query(Notification)
                .filter(Notification.user_id == user_id)
                .filter(Notification.related_article_id == item["id"])
                .filter(Notification.notification_type == "critical_article")
                .first()
            )
            if not existing:
                db.add(Notification(
                    user_id=user_id,
                    message=f"Critical update: {item['title']}",
                    notification_type="critical_article",
                    related_article_id=item["id"],
                ))

    revisions = get_todays_revisions(user_id)
    for task in revisions:
        existing = (
            db.query(Notification)
            .filter(Notification.user_id == user_id)
            .filter(Notification.related_article_id == task["article_id"])
            .filter(Notification.notification_type == "revision_due")
            .first()
        )
        if not existing:
            db.add(Notification(
                user_id=user_id,
                message=f"Revision due: {task['title']}",
                notification_type="revision_due",
                related_article_id=task["article_id"],
            ))

    db.commit()
    db.close()


@router.get("/notifications/{user_id}")
def get_notifications(user_id: int):
    generate_notifications_for_user(user_id)  # refresh before returning

    db = SessionLocal()
    notifications = (
        db.query(Notification)
        .filter(Notification.user_id == user_id)
        .order_by(Notification.created_at.desc())
        .limit(20)
        .all()
    )
    unread_count = db.query(Notification).filter(
        Notification.user_id == user_id, Notification.is_read == False  # noqa: E712
    ).count()
    db.close()

    return {
        "unread_count": unread_count,
        "notifications": [
            {
                "id": n.id,
                "message": n.message,
                "type": n.notification_type,
                "is_read": n.is_read,
                "created_at": str(n.created_at),
            }
            for n in notifications
        ],
    }


@router.post("/notifications/{notification_id}/read")
def mark_notification_read(notification_id: int):
    db = SessionLocal()
    notification = db.query(Notification).filter(Notification.id == notification_id).first()
    if notification:
        notification.is_read = True
        db.commit()
    db.close()
    return {"message": "Marked as read"}