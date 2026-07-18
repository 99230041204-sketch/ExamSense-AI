from backend.database.connection import SessionLocal
from backend.database.models import Article

db = SessionLocal()
articles = db.query(Article).filter(Article.mcqs_generated == True).all()
for a in articles:
    a.mcqs_generated = False
    a.generated_mcqs = []
db.commit()
db.close()
print(f"Reset MCQ generation flag on {len(articles)} articles")