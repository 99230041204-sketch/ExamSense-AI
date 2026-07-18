"""
users.py — API endpoints for student registration and profile management.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from datetime import date
from backend.database.models import QuizResult, ReadHistory, RevisionSchedule, Article
from backend.database.connection import get_db
from backend.database.models import User

router = APIRouter(prefix="/api/users", tags=["users"])


class UserRegisterRequest(BaseModel):
    name: str
    email: str
    target_exam: str
    exam_date: Optional[date] = None
    weak_subjects: list[str] = []
    strong_subjects: list[str] = []


@router.post("/register")
def register_user(payload: UserRegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        name=payload.name,
        email=payload.email,
        target_exam=payload.target_exam,
        exam_date=payload.exam_date,
        weak_subjects=payload.weak_subjects,
        strong_subjects=payload.strong_subjects,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"id": user.id, "message": "User registered successfully"}


@router.get("/profile/{user_id}")
def get_profile(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "target_exam": user.target_exam,
        "exam_date": str(user.exam_date) if user.exam_date else None,
        "weak_subjects": user.weak_subjects,
        "strong_subjects": user.strong_subjects,
    }


class UserUpdateRequest(BaseModel):
    weak_subjects: Optional[list[str]] = None
    strong_subjects: Optional[list[str]] = None
    exam_date: Optional[date] = None


@router.put("/profile/{user_id}")
def update_profile(user_id: int, payload: UserUpdateRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if payload.weak_subjects is not None:
        user.weak_subjects = payload.weak_subjects
    if payload.strong_subjects is not None:
        user.strong_subjects = payload.strong_subjects
    if payload.exam_date is not None:
        user.exam_date = payload.exam_date

    db.commit()
    return {"message": "Profile updated"}

@router.get("/dashboard/{user_id}")
def get_dashboard_summary(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Reading stats
    articles_read = db.query(ReadHistory).filter(ReadHistory.user_id == user_id).count()

    # Revision stats
    total_revisions = db.query(RevisionSchedule).filter(RevisionSchedule.user_id == user_id).count()
    completed_revisions = (
        db.query(RevisionSchedule)
        .filter(RevisionSchedule.user_id == user_id)
        .filter(RevisionSchedule.completed == True)  # noqa: E712
        .count()
    )
    revision_completion_rate = (
        round((completed_revisions / total_revisions) * 100, 1) if total_revisions > 0 else 0
    )

    # Quiz accuracy overall
    all_results = db.query(QuizResult).filter(QuizResult.user_id == user_id).all()
    total_attempted = len(all_results)
    total_correct = sum(1 for r in all_results if r.is_correct)
    overall_accuracy = round((total_correct / total_attempted) * 100, 1) if total_attempted > 0 else 0

    return {
        "user_id": user_id,
        "target_exam": user.target_exam,
        "articles_read": articles_read,
        "revision_completion_rate": revision_completion_rate,
        "total_revisions_scheduled": total_revisions,
        "completed_revisions": completed_revisions,
        "quiz_total_attempted": total_attempted,
        "quiz_overall_accuracy": overall_accuracy,
        "weak_subjects": user.weak_subjects,
        "strong_subjects": user.strong_subjects,
    }