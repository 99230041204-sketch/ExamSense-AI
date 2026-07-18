from backend.knowledge.graph import get_driver, close_driver
from backend.database.connection import SessionLocal
from backend.database.models import Article

driver = get_driver()
with driver.session() as session:
    session.run("MATCH (n) DETACH DELETE n")
print("Graph wiped clean")
close_driver()

db = SessionLocal()
articles = db.query(Article).all()
for a in articles:
    a.graph_inserted = False
db.commit()
db.close()
print(f"Reset graph_inserted flag on {len(articles)} articles")