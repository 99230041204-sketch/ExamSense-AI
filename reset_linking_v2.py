from backend.database.connection import SessionLocal
from backend.database.models import Article

db = SessionLocal()
articles = db.query(Article).all()
for a in articles:
    a.revision_package = []
    a.revision_package_linked = False
db.commit()
db.close()
print(f"Reset linking on {len(articles)} articles")