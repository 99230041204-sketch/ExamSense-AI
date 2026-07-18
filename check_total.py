from backend.database.connection import SessionLocal
from backend.database.models import Article

db = SessionLocal()
total = db.query(Article).count()
print("Total articles in DB:", total)
db.close()