"""
api/pipeline.py
Endpoints for triggering and inspecting the news pipeline, plus
article search/filtering.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.database.models import Article
from backend.pipeline.collector import run_collection

router = APIRouter(prefix="/api", tags=["pipeline"])


@router.get("/pipeline/run")
def trigger_pipeline_run():
    """Manually trigger one collection cycle immediately (doesn't wait for the schedule)."""
    summary = run_collection()
    return {"status": "completed", "summary": summary}


@router.get("/articles")
def list_articles(limit: int = 50, source: str | None = None, db: Session = Depends(get_db)):
    """Get recently collected articles, optionally filtered by source."""
    query = db.query(Article).order_by(Article.created_at.desc())
    if source:
        query = query.filter(Article.source == source)
    articles = query.limit(limit).all()
    return [
        {
            "id": a.id,
            "title": a.title,
            "source": a.source,
            "url": a.url,
            "published_date": str(a.published_date) if a.published_date else None,
            "created_at": str(a.created_at),
        }
        for a in articles
    ]


@router.get("/articles/search")
def search_articles(
    q: str = None,
    source: str = None,
    subject: str = None,
    importance: str = None,
    limit: int = 20,
    db: Session = Depends(get_db),
):
    """Search and filter articles by keyword, source, subject, or importance level."""
    query = db.query(Article)
    if q:
        query = query.filter(Article.title.ilike(f"%{q}%"))
    if source:
        query = query.filter(Article.source == source)
    if importance:
        query = query.filter(Article.importance_level == importance)
    results = query.order_by(Article.created_at.desc()).limit(limit).all()

    if subject:
        results = [a for a in results if subject in (a.subjects or [])]

    return {
        "count": len(results),
        "results": [
            {
                "id": a.id,
                "title": a.title,
                "source": a.source,
                "importance_level": a.importance_level,
                "subjects": a.subjects,
                "published_date": str(a.published_date) if a.published_date else None,
            }
            for a in results
        ],
    }


@router.get("/articles/{article_id}")
def get_article(article_id: int, db: Session = Depends(get_db)):
    """Get a single article. Full intelligence profile fields will populate as later modules run."""
    a = db.query(Article).filter(Article.id == article_id).first()
    if not a:
        return {"error": "Article not found"}
    return {
        "id": a.id,
        "title": a.title,
        "body": a.body,
        "source": a.source,
        "url": a.url,
        "published_date": str(a.published_date) if a.published_date else None,
        "subjects": a.subjects,
        "entities": a.entities,
        "importance_level": a.importance_level,
        "ssc_score": a.ssc_score,
        "ibps_score": a.ibps_score,
        "upsc_score": a.upsc_score,
        "explainability": a.explainability,
        "syllabus_topics": a.syllabus_topics,
    }