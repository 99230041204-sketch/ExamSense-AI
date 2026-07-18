"""
quiz.py — API endpoints for quiz attempts using generated MCQs.
"""
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from backend.database.connection import SessionLocal
from backend.database.models import Article, QuizResult

router = APIRouter(prefix="/api", tags=["quiz"])


@router.get("/quiz/{user_id}")
def get_quiz(user_id: int, limit: int = 5):
    """
    Returns a set of generated MCQs for the student to attempt, pulled
    from their personalized feed articles.
    """
    from backend.personalization.recommender import get_daily_feed

    feed = get_daily_feed(user_id, feed_size=limit)
    db = SessionLocal()
    quiz_questions = []

    for item in feed:
        article = db.query(Article).filter(Article.id == item["id"]).first()
        if article and article.generated_mcqs:
            for q in article.generated_mcqs:
                quiz_questions.append({
                    "article_id": article.id,
                    "question_id": q.get("question_id"),  # now populated
                    "question": q["question"],
                    "options": q["options"],
                    "correct_option": q["correct_option"],
                })
    db.close()

    return {"user_id": user_id, "count": len(quiz_questions), "questions": quiz_questions}


class QuizSubmitRequest(BaseModel):
    user_id: int
    article_id: int
    question_id: Optional[int] = None
    question_text: str
    selected_option: str
    correct_option: str
    time_taken: int = 0


@router.post("/quiz/submit")
def submit_quiz_answer(payload: QuizSubmitRequest):
    is_correct = payload.selected_option.lower() == payload.correct_option.lower()

    db = SessionLocal()
    result = QuizResult(
        user_id=payload.user_id,
        question_id=payload.question_id,
        selected_option=payload.selected_option,
        is_correct=is_correct,
        time_taken=payload.time_taken,
    )
    db.add(result)
    db.commit()
    db.close()

    return {"correct": is_correct, "correct_option": payload.correct_option}


@router.get("/quiz/results/{user_id}")
def get_quiz_results(user_id: int):
    db = SessionLocal()
    results = db.query(QuizResult).filter(QuizResult.user_id == user_id).all()
    db.close()

    total = len(results)
    correct = sum(1 for r in results if r.is_correct)
    accuracy = round((correct / total * 100), 1) if total > 0 else 0

    return {
        "user_id": user_id,
        "total_attempted": total,
        "correct": correct,
        "accuracy_percent": accuracy,
    }