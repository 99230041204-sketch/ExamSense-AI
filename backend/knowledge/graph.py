"""
graph.py — MODULE 8: Knowledge Graph

Stores articles, entities (organizations, people, schemes), and their
relationships in Neo4j, enabling graph-based queries across all
collected articles.
"""
import re
from sqlalchemy.orm import Session
from backend.database.connection import SessionLocal
from backend.database.models import Article
import logging
from neo4j import GraphDatabase
from backend.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("graph")

_driver = None

def get_driver():
    global _driver
    if _driver is None:
        _driver = GraphDatabase.driver(
            settings.NEO4J_URI,
            auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
        )
    return _driver


def close_driver():
    global _driver
    if _driver is not None:
        _driver.close()
        _driver = None

# Common document-title prefixes that sometimes get captured as part of
# an entity name — strip these before the real organization name
DOCUMENT_PREFIXES = [
    "Master Direction", "Master Circular", "Circular", "Notification",
    "Press Release", "Direction",
]

def clean_entity_name(name: str) -> str:
    name = name.strip()

    def strip_leading_quotes(text):
        return re.sub(r"^[’'‘\"`]+", "", text).strip()

    name = strip_leading_quotes(name)

    for cutoff in [" - ", " – ", "/", "(", ".org", "http"]:
        if cutoff in name:
            name = name.split(cutoff)[0].strip()

    for prefix in DOCUMENT_PREFIXES:
        if name.startswith(prefix):
            name = name[len(prefix):].strip(" –-:").strip()

    name = re.sub(r"^(the|The)\s+", "", name).strip()
    name = strip_leading_quotes(name)  # run again — removing "the" can expose a new leading quote

    name = re.sub(r"[’'`]s?$", "", name).strip()
    name = name.rstrip(".,;:'\"")

    return name.strip()

from backend.pipeline.cleaner import ORG_NORMALIZATION_MAP

KNOWN_CANONICAL_ORGS = list(set(ORG_NORMALIZATION_MAP.values()))

def collapse_to_canonical(name: str) -> str:
    for canonical in KNOWN_CANONICAL_ORGS:
        if name == canonical:
            return name
        # Longer name that starts with the canonical form (trailing junk)
        if name.startswith(canonical):
            return canonical
        # Shorter genuine variant (e.g. "Reserve Bank" vs "Reserve Bank of
        # India") — only collapse if it's a substantial prefix (60%+ of
        # canonical length), to avoid over-matching unrelated short names
        if canonical.startswith(name) and len(name) >= len(canonical) * 0.5:
            return canonical
    return name
def insert_article(article_id: int, title: str, source: str, subjects: list, entities: dict):
    """
    Creates a graph node for this article, plus nodes for every entity
    it mentions (organizations, people, schemes, acts), connected via
    MENTIONS relationships. Uses MERGE (not CREATE) so re-running this
    on the same article/entity doesn't create duplicates.
    """
    driver = get_driver()

    with driver.session() as session:
        # Create the Article node itself
        session.run(
            """
            MERGE (a:Article {id: $article_id})
            SET a.title = $title, a.source = $source
            """,
            article_id=article_id, title=title, source=source
        )

        # Connect article to its subject/topic nodes
        for subject in subjects:
            session.run(
                """
                MERGE (t:Topic {name: $subject})
                MERGE (a:Article {id: $article_id})
                MERGE (a)-[:COVERS_TOPIC]->(t)
                """,
                subject=subject, article_id=article_id
            )

        # Map entity categories to graph node labels
        entity_label_map = {
            "organizations": "Organization",
            "people": "Person",
            "places": "Place",
            "schemes": "Scheme",
            "acts_policies": "Act",
        }

        for category, node_label in entity_label_map.items():
            for raw_entity_name in entities.get(category, []):
                entity_name = clean_entity_name(raw_entity_name)
                entity_name = collapse_to_canonical(entity_name)
                if not entity_name or len(entity_name) < 2:
                    continue
                session.run(
                    f"""
                    MERGE (e:{node_label} {{name: $entity_name}})
                    MERGE (a:Article {{id: $article_id}})
                    MERGE (a)-[:MENTIONS]->(e)
                    """,
                    entity_name=entity_name, article_id=article_id
                )

def run_graph_pipeline() -> dict:
    """
    Inserts every scored article (Module 5 done) into the knowledge
    graph that hasn't been inserted yet.
    """
    logger.info("=== Starting knowledge graph insertion cycle ===")
    db: Session = SessionLocal()
    summary = {"processed": 0, "inserted": 0}

    try:
        articles = (
            db.query(Article)
            .filter(Article.ssc_score != None)  # noqa: E711
            .filter(Article.graph_inserted == False)  # noqa: E712
            .all()
        )
        summary["processed"] = len(articles)

        for article in articles:
            insert_article(
                article_id=article.id,
                title=article.title,
                source=article.source,
                subjects=article.subjects or [],
                entities=article.entities or {},
            )
            article.graph_inserted = True
            db.commit()
            summary["inserted"] += 1

    finally:
        db.close()

    logger.info(f"=== Graph insertion cycle complete: {summary} ===")
    return summary


if __name__ == "__main__":
    run_graph_pipeline()