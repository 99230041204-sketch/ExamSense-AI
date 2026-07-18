"""
mcq_generator.py — MODULE 9: MCQ Generation Engine

Generates practice MCQs from articles using the Gemini API, tailored
per exam type, with structured JSON output.
"""

import json
import logging
import time
import re
from google import genai
from backend.config import settings
from sqlalchemy.orm import Session
from backend.database.connection import SessionLocal
from backend.database.models import Article

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mcq_generator")

_client = None

def _get_client():
    global _client
    if _client is None:
        _client = genai.Client(api_key=settings.GEMINI_API_KEY)
    return _client


MCQ_PROMPT_TEMPLATE = """You are an expert question setter for {exam_name} exam preparation.

Based on the following news article, generate {num_questions} multiple choice questions.
Each question must have exactly 4 options with exactly one correct answer.
Focus on facts likely to be tested in {exam_name}'s General Awareness / Current Affairs section.

IMPORTANT: If this article covers multiple distinct topics (e.g. a price/market
report that also references unrelated geopolitical background), generate
questions ONLY about the article's PRIMARY subject (indicated by its title),
not about tangential or contextual mentions of other topics.

Difficulty: Medium

Respond ONLY with a valid JSON array, no other text, no markdown formatting, no code fences.
Format exactly like this:
[
  {{
    "question": "question text here",
    "options": {{"a": "option A", "b": "option B", "c": "option C", "d": "option D"}},
    "correct_option": "a"
  }}
]

Article Title: {title}
Article Text: {body}
"""


def generate_mcqs(title: str, body: str, exam_name: str, num_questions: int = 3) -> list:
    """
    Sends the article to Gemini and returns a list of parsed MCQ dicts.
    Returns an empty list if generation or parsing fails — logged, not crashed.
    """
    client = _get_client()
    prompt = MCQ_PROMPT_TEMPLATE.format(
        exam_name=exam_name,
        num_questions=num_questions,
        title=title,
        body=body[:2000],  # keep prompt reasonably sized
    )

    try:
        response = client.models.generate_content(
            model="gemini-3.1-flash-lite",
            contents=prompt,
        )
        raw_text = response.text.strip()

        # Defensive cleanup: sometimes models wrap JSON in code fences
        # despite instructions not to — strip them if present
        raw_text = re.sub(r"^```json\s*|\s*```$", "", raw_text, flags=re.MULTILINE).strip()

        mcqs = json.loads(raw_text)
        return mcqs

    except json.JSONDecodeError as e:
        logger.warning(f"Failed to parse MCQ JSON for '{title[:50]}': {e}")
        return []
    except Exception as e:
        logger.error(f"MCQ generation failed for '{title[:50]}': {e}")
        return []
    
def run_mcq_generation_pipeline(limit: int = None) -> dict:
    """
    Generates MCQs for scored articles that don't have them yet.
    Uses the article's highest-scoring exam (importance_level basis)
    to tailor question difficulty/focus. Paces requests to respect
    Gemini's free-tier rate limit (~15 RPM = ~1 request per 4 seconds).
    """
    logger.info("=== Starting MCQ generation cycle ===")
    db: Session = SessionLocal()
    summary = {"processed": 0, "generated": 0, "failed": 0}

    try:
        query = (
            db.query(Article)
            .filter(Article.ssc_score != None)  # noqa: E711
            .filter(Article.mcqs_generated == False)  # noqa: E712
        )
        if limit:
            query = query.limit(limit)
        articles = query.all()
        summary["processed"] = len(articles)

        for i, article in enumerate(articles, start=1):
            # Pick whichever exam scored highest for this article
            scores = {"SSC CGL": article.ssc_score, "IBPS PO": article.ibps_score, "UPSC CSE": article.upsc_score}
            best_exam = max(scores, key=scores.get)

            mcqs = generate_mcqs(article.title, article.body, exam_name=best_exam, num_questions=3)

            if mcqs:
                question_ids = sync_mcqs_to_question_table(article.id, mcqs, best_exam, db)
                # Attach the real question_id to each MCQ dict so the API/frontend can use it
                for mcq, qid in zip(mcqs, question_ids):
                    mcq["question_id"] = qid

            article.generated_mcqs = mcqs
            article.mcqs_generated = True

            if mcqs:
                summary["generated"] += 1
            else:
                summary["failed"] += 1

            db.commit()
            logger.info(f"[{i}/{len(articles)}] {article.title[:50]} -> {len(mcqs)} MCQs")

            time.sleep(4.5)  # pace requests, stay under ~15 RPM free tier limit

    finally:
        db.close()

    logger.info(f"=== MCQ generation cycle complete: {summary} ===")
    return summary
from backend.database.models import Question


def sync_mcqs_to_question_table(article_id: int, mcqs: list, exam_name: str, db) -> list:
    """
    Inserts each generated MCQ as a real row in the Question table,
    so QuizResult.question_id can properly reference it (previously
    always null, since generated MCQs only existed as JSON on the
    Article row). Returns the list of created Question IDs.
    """
    question_ids = []

    for mcq in mcqs:
        options = mcq.get("options", {})
        question = Question(
            question_text=mcq.get("question", ""),
            option_a=options.get("a", ""),
            option_b=options.get("b", ""),
            option_c=options.get("c", ""),
            option_d=options.get("d", ""),
            correct_option=mcq.get("correct_option", ""),
            exam_name=exam_name,
            year=None,  # generated, not a real past-year question
            subject=None,
            source="ai_generated",
            article_id=article_id,
        )
        db.add(question)
        db.flush()  # get the id without committing yet
        question_ids.append(question.id)

    return question_ids

if __name__ == "__main__":
    run_mcq_generation_pipeline()