from backend.database.connection import SessionLocal
from backend.database.models import Article
from backend.knowledge.mcq_generator import generate_mcqs

db = SessionLocal()
article = db.query(Article).filter(Article.title.like("%Gold Rate Today%")).first()
db.close()

mcqs = generate_mcqs(article.title, article.body, exam_name="SSC CGL", num_questions=3)
for q in mcqs:
    print(f"\nQ: {q['question']}")
    for k, v in q['options'].items():
        print(f"  {k}) {v}")