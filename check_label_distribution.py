from collections import Counter
from backend.database.connection import SessionLocal
from backend.database.models import Article

db = SessionLocal()
articles = db.query(Article).filter(Article.manual_subjects != None).all()

counter = Counter()
for a in articles:
    if a.manual_subjects:
        for label in a.manual_subjects:
            counter[label] += 1

print(f"Total labeled articles: {len(articles)}\n")
print("Label distribution:")
for label, count in counter.most_common():
    print(f"  {count:4d} | {label}")

db.close()