"""
bookmarks.py — Save/unsave articles for later, separate from read history.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.database.connection import SessionLocal
from backend.database.models import Bookmark, Article

router = APIRouter(prefix="/api", tags=["bookmarks"])


class BookmarkRequest(BaseModel):
    user_id: int
    article_id: int


@router.post("/bookmarks")
def add_bookmark(payload: BookmarkRequest):
    db = SessionLocal()
    existing = (
        db.query(Bookmark)
        .filter(Bookmark.user_id == payload.user_id, Bookmark.article_id == payload.article_id)
        .first()
    )
    if existing:
        db.close()
        return {"message": "Already bookmarked"}

    bookmark = Bookmark(user_id=payload.user_id, article_id=payload.article_id)
    db.add(bookmark)
    db.commit()
    db.close()
    return {"message": "Bookmarked"}


@router.delete("/bookmarks")
def remove_bookmark(payload: BookmarkRequest):
    db = SessionLocal()
    bookmark = (
        db.query(Bookmark)
        .filter(Bookmark.user_id == payload.user_id, Bookmark.article_id == payload.article_id)
        .first()
    )
    if bookmark:
        db.delete(bookmark)
        db.commit()
    db.close()
    return {"message": "Removed"}


@router.get("/bookmarks/{user_id}")
def get_bookmarks(user_id: int):
    db = SessionLocal()
    bookmarks = db.query(Bookmark).filter(Bookmark.user_id == user_id).all()
    result = []
    for b in bookmarks:
        article = db.query(Article).filter(Article.id == b.article_id).first()
        if article:
            result.append({
                "id": article.id,
                "title": article.title,
                "source": article.source,
                "importance_level": article.importance_level,
            })
    db.close()
    return {"user_id": user_id, "count": len(result), "bookmarks": result}