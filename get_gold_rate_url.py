from backend.database.connection import SessionLocal
from backend.database.models import Article

db = SessionLocal()
article = db.query(Article).filter(Article.title.like("%Gold Rate Today%")).first()
print(article.url)
db.close()