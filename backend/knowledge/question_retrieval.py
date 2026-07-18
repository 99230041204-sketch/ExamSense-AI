"""
question_retrieval.py — MODULE 7: Previous Year Question Retrieval

For each article, finds the most similar previous year questions using
Sentence-BERT embeddings + FAISS for fast similarity search.
"""
from sqlalchemy.orm import Session
from backend.database.connection import SessionLocal
from backend.database.models import Article
import json
import logging
from pathlib import Path

import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("question_retrieval")

BASE_DIR = Path(__file__).resolve().parent.parent.parent
QUESTION_BANK_PATH = BASE_DIR / "data" / "previous_questions" / "final_question_bank.json"
INDEX_CACHE_PATH = BASE_DIR / "data" / "previous_questions" / "faiss_index.bin"
EMBEDDINGS_CACHE_PATH = BASE_DIR / "data" / "previous_questions" / "embeddings.npy"

_model = None
_index = None
_questions = None


def _get_model():
    global _model
    if _model is None:
        logger.info("Loading Sentence-BERT model (first call only)...")
        _model = SentenceTransformer("all-MiniLM-L6-v2")
        _model.encode(["test"])  # force full load, same lesson as Module 4's classifier
    return _model


def _load_questions():
    global _questions
    if _questions is None:
        with open(QUESTION_BANK_PATH, "r", encoding="utf-8") as f:
            _questions = json.load(f)
    return _questions


def build_index():
    """
    Encodes all questions into embeddings and builds a FAISS index.
    Caches both to disk, so this expensive step only runs once (or
    whenever the question bank changes) — not every time we start up.
    """
    global _index

    if INDEX_CACHE_PATH.exists() and EMBEDDINGS_CACHE_PATH.exists():
        logger.info("Loading cached FAISS index from disk...")
        _index = faiss.read_index(str(INDEX_CACHE_PATH))
        return _index

    logger.info("No cache found — building FAISS index from scratch (one-time cost)...")
    questions = _load_questions()
    model = _get_model()

    texts = [q["question_text"] for q in questions]
    embeddings = model.encode(texts, show_progress_bar=True, batch_size=32)
    embeddings = np.array(embeddings).astype("float32")

    # Normalize vectors so inner product = cosine similarity
    faiss.normalize_L2(embeddings)

    dimension = embeddings.shape[1]
    index = faiss.IndexFlatIP(dimension)  # IP = inner product (cosine similarity, given normalized vectors)
    index.add(embeddings)

    faiss.write_index(index, str(INDEX_CACHE_PATH))
    np.save(EMBEDDINGS_CACHE_PATH, embeddings)

    _index = index
    logger.info(f"Index built and cached: {len(questions)} questions")
    return _index


def find_similar_questions(article_text: str, top_k: int = 5, min_similarity: float = 0.3) -> list:
    """
    Given article text, returns the top_k most similar previous year
    questions, each with a similarity score (0-1, higher = more similar).
    """
    model = _get_model()
    questions = _load_questions()
    index = _index if _index is not None else build_index()

    query_embedding = model.encode([article_text[:500]])  # truncate, same lesson as Module 4
    query_embedding = np.array(query_embedding).astype("float32")
    faiss.normalize_L2(query_embedding)

    scores, indices = index.search(query_embedding, top_k)

    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx == -1 or score < min_similarity:
            continue
        q = questions[idx]
        results.append({
            "question_text": q["question_text"],
            "exam": q["exam"],
            "year": q["year"],
            "similarity": round(float(score), 3),
        })

    return results

def run_question_retrieval_pipeline() -> dict:
    """
    Finds similar previous year questions for every scored article
    (Module 5 done) that hasn't been linked yet.
    """
    logger.info("=== Starting question retrieval cycle ===")
    build_index()  # ensures index is ready before processing

    db: Session = SessionLocal()
    summary = {"processed": 0, "linked": 0, "no_matches": 0}

    try:
        articles = (
            db.query(Article)
            .filter(Article.ssc_score != None)  # noqa: E711
            .filter(Article.questions_linked == False)  # noqa: E712
            .all()
        )
        summary["processed"] = len(articles)

        for article in articles:
            text = f"{article.title}. {article.body}"
            similar = find_similar_questions(text, top_k=5)
            article.similar_questions = similar
            article.questions_linked = True

            if similar:
                summary["linked"] += 1
            else:
                summary["no_matches"] += 1

            db.commit()

    finally:
        db.close()

    logger.info(f"=== Question retrieval cycle complete: {summary} ===")
    return summary


if __name__ == "__main__":
    run_question_retrieval_pipeline()