"""
chatbot.py — MODULE 12: AI Tutor Chatbot

Conversational tutor that answers student questions with awareness of
their exam target, weak subjects, and recent relevant articles.
"""
from sqlalchemy.orm import Session
from backend.database.connection import SessionLocal
from backend.database.models import User, Article
import logging
from google import genai
from backend.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("chatbot")

_client = None

def _get_client():
    global _client
    if _client is None:
        _client = genai.Client(api_key=settings.GEMINI_API_KEY)
    return _client


SYSTEM_PROMPT_TEMPLATE = """You are ExamSense AI Tutor, an expert mentor for competitive exam preparation.

Student Profile:
- Target exam: {target_exam}
- Weak subjects: {weak_subjects}
- Strong subjects: {strong_subjects}

Recent important articles the student has access to:
{recent_articles}

Answer the student's question in simple, exam-focused language. Keep responses concise
and directly useful for {target_exam} preparation. If relevant, connect your answer to
one of the recent articles listed above.
"""


def chat(user_message: str, student_context: dict) -> str:
    """
    Sends a student's message to Gemini along with their profile context,
    returns the tutor's response as plain text.
    """
    client = _get_client()

    articles_text = "\n".join(
        f"- {a['title']} ({a['importance_level']})"
        for a in student_context.get("recent_articles", [])
    ) or "No recent articles available."

    system_prompt = SYSTEM_PROMPT_TEMPLATE.format(
        target_exam=student_context.get("target_exam", "General"),
        weak_subjects=", ".join(student_context.get("weak_subjects", [])) or "None specified",
        strong_subjects=", ".join(student_context.get("strong_subjects", [])) or "None specified",
        recent_articles=articles_text,
    )

    full_prompt = f"{system_prompt}\n\nStudent's question: {user_message}"

    try:
        response = client.models.generate_content(
            model="gemini-3.1-flash-lite",
            contents=full_prompt,
        )
        return response.text.strip()
    except Exception as e:
        logger.error(f"Chatbot request failed: {e}")
        return "Sorry, I'm having trouble responding right now. Please try again."
    
def build_student_context(user_id: int, num_recent_articles: int = 5) -> dict:
    """
    Pulls a real student's profile and their most relevant recent
    articles from the database, formatted for the chatbot prompt.
    """
    db: Session = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return {}

        score_column_map = {"SSC CGL": Article.ssc_score, "IBPS PO": Article.ibps_score, "UPSC CSE": Article.upsc_score}
        score_column = score_column_map.get(user.target_exam)

        recent_articles = []
        if score_column is not None:
            top_articles = (
                db.query(Article)
                .filter(score_column > 6)
                .order_by(score_column.desc())
                .limit(num_recent_articles)
                .all()
            )
            recent_articles = [
                {"title": a.title, "importance_level": a.importance_level}
                for a in top_articles
            ]

        return {
            "target_exam": user.target_exam,
            "weak_subjects": user.weak_subjects or [],
            "strong_subjects": user.strong_subjects or [],
            "recent_articles": recent_articles,
        }

    finally:
        db.close()


def chat_with_user(user_id: int, message: str) -> str:
    """Convenience function: builds context for a real user, then chats."""
    context = build_student_context(user_id)
    if not context:
        return "I couldn't find your student profile. Please make sure you're registered."
    return chat(message, context)