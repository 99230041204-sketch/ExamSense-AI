from collections import Counter
from backend.database.connection import SessionLocal
from backend.database.models import Article

db = SessionLocal()
articles = db.query(Article).filter(Article.subjects_classified == True).all()

counter = Counter()
empty_count = 0

for a in articles:
    if a.subjects:
        for label in a.subjects:
            counter[label] += 1
    else:
        empty_count += 1

print(f"Total classified articles: {len(articles)}")
print(f"Articles with ZERO labels: {empty_count}\n")
print("Label distribution:")
for label, count in counter.most_common():
    print(f"  {count:4d} | {label}")

db.close()