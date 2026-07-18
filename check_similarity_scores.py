from backend.database.connection import SessionLocal
from backend.database.models import Article

db = SessionLocal()
article = db.query(Article).filter(Article.title.like("%Supreme Court refuses to stay bail%")).first()
db.close()

print(f"Title: {article.title}\n")
for q in article.similar_questions:
    print(f"[{q['similarity']}] ({q['exam']} {q['year']}) {q['question_text'][:90]}")