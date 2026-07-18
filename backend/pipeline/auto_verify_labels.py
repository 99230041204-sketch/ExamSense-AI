"""
auto_verify_labels.py — Uses Gemini to automatically verify questionable
manual labels, instead of manual review. Built specifically to clean up
the Science-and-Technology/Polity co-occurrence contamination found in
the original manual labeling session.
"""

import logging
import time
from google import genai
from backend.config import settings
from backend.database.connection import SessionLocal
from backend.database.models import Article

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("auto_verify")

_client = None

def _get_client():
    global _client
    if _client is None:
        _client = genai.Client(api_key=settings.GEMINI_API_KEY)
    return _client


VERIFY_PROMPT = """You are verifying a topic label for a news article, for an Indian competitive exam prep platform.

Article title: {title}
Article text (excerpt): {body}

Question: Does this article GENUINELY and SUBSTANTIALLY involve "{category}" as a real topic — 
not just a passing mention, and not confused with a different but related category?

Respond with ONLY one word: YES or NO.
"""


def verify_label(title: str, body: str, category: str) -> bool:
    client = _get_client()
    prompt = VERIFY_PROMPT.format(title=title, body=body[:600], category=category)

    try:
        response = client.models.generate_content(
            model="gemini-3.1-flash-lite",
            contents=prompt,
        )
        answer = response.text.strip().upper()
        return answer.startswith("YES")
    except Exception as e:
        logger.error(f"Verification failed for '{title[:50]}': {e}")
        return True  # fail safe: keep the label if verification errors out, don't silently delete


def auto_clean_cooccurring(category_a: str, category_b: str):
    """
    Automatically verifies (via Gemini) whether category_a genuinely
    applies to every article also tagged category_b, removing it where
    the model says no.
    """
    db = SessionLocal()
    articles = db.query(Article).filter(Article.manual_subjects != None).all()
    articles = [
        a for a in articles
        if category_a in (a.manual_subjects or []) and category_b in (a.manual_subjects or [])
    ]

    logger.info(f"Verifying {len(articles)} articles labeled both '{category_a}' and '{category_b}'...")

    removed_count = 0
    for i, article in enumerate(articles, start=1):
        is_valid = verify_label(article.title, article.body, category_a)

        if not is_valid:
            article.manual_subjects = [s for s in article.manual_subjects if s != category_a]
            db.commit()
            removed_count += 1

        logger.info(f"[{i}/{len(articles)}] {article.title[:50]} -> {'KEEP' if is_valid else 'REMOVED'}")
        time.sleep(4.5)  # respect Gemini free-tier rate limit, same pacing as Module 9

    db.close()
    logger.info(f"=== Done. Removed '{category_a}' from {removed_count}/{len(articles)} articles. ===")


if __name__ == "__main__":
    auto_clean_cooccurring("Science and Technology", "Polity and Governance")