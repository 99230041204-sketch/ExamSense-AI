"""
feed.py — API endpoints for personalized daily feed and study plan.
"""

from fastapi import APIRouter, HTTPException
from backend.personalization.recommender import get_daily_feed

router = APIRouter(prefix="/api", tags=["feed"])


@router.get("/feed/{user_id}")
def get_feed(user_id: int):
    feed = get_daily_feed(user_id=user_id)
    if not feed:
        return {"user_id": user_id, "feed": [], "message": "No relevant articles found, or user not found"}
    return {"user_id": user_id, "count": len(feed), "feed": feed}