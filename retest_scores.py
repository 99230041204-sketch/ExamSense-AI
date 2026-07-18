from backend.database.connection import SessionLocal
from backend.database.models import Article

db = SessionLocal()
articles = db.query(Article).all()
for a in articles:
    a.ssc_score = None
    a.ibps_score = None
    a.upsc_score = None
    a.importance_level = None
    a.explainability = None
    a.syllabus_topics = []
db.commit()
db.close()
print(f"Reset scores on {len(articles)} articles")