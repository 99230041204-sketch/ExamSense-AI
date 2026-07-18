from backend.database.connection import SessionLocal
from backend.database.models import Article

db = SessionLocal()
remaining = db.query(Article).filter(Article.manual_subjects.contains(["Science and Technology"])).count()
db.close()
print(f"Articles still labeled 'Science and Technology': {remaining}")