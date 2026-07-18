from backend.database.connection import SessionLocal
from backend.database.models import Article

db = SessionLocal()

# Check our known problem case one more time, all the way through
article = db.query(Article).filter(Article.title.like("%AIADMK complains%")).first()
print(f"Title: {article.title}")
print(f"Subjects: {article.subjects}")
print(f"SSC: {article.ssc_score} | IBPS: {article.ibps_score} | UPSC: {article.upsc_score}")
print(f"Importance: {article.importance_level}")
print(f"Syllabus topics: {article.syllabus_topics}")

# Confirm all articles have scores again
total = db.query(Article).count()
scored = db.query(Article).filter(Article.ssc_score != None).count()
print(f"\nTotal articles: {total}, scored: {scored}")

db.close()