from backend.database.connection import SessionLocal
from backend.database.models import Article, Question

db = SessionLocal()

article = db.query(Article).filter(Article.mcqs_generated == True).filter(Article.generated_mcqs != []).first()
print("Sample generated_mcqs:")
for q in article.generated_mcqs:
    print(f"  question_id: {q.get('question_id')}, question: {q['question'][:60]}")

total_ai_questions = db.query(Question).filter(Question.source == "ai_generated").count()
print(f"\nTotal AI-generated Question rows created: {total_ai_questions}")

db.close()