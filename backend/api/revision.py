"""
revision.py — API endpoints for spaced-repetition revision tasks.
"""

from fastapi import APIRouter
from pydantic import BaseModel
from backend.personalization.revision import (
    mark_article_read,
    get_todays_revisions,
    mark_revision_complete,
)

router = APIRouter(prefix="/api", tags=["revision"])


class MarkReadRequest(BaseModel):
    user_id: int
    article_id: int


@router.post("/articles/mark-read")
def mark_read(payload: MarkReadRequest):
    mark_article_read(payload.user_id, payload.article_id)
    return {"message": "Marked as read, revisions scheduled"}


@router.get("/revision/{user_id}")
def get_revisions(user_id: int):
    tasks = get_todays_revisions(user_id)
    return {"user_id": user_id, "count": len(tasks), "tasks": tasks}


class CompleteRevisionRequest(BaseModel):
    user_id: int
    article_id: int
    revision_number: int


@router.post("/revision/complete")
def complete_revision(payload: CompleteRevisionRequest):
    mark_revision_complete(payload.user_id, payload.article_id, payload.revision_number)
    return {"message": "Revision marked complete"}