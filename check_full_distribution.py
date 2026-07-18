from collections import Counter
from backend.database.connection import SessionLocal
from backend.database.models import Article

db = SessionLocal()
labeled = db.query(Article).filter(Article.manual_subjects != None).filter(Article.manual_subjects != []).all()
db.close()

print(f"Total manually labeled articles: {len(labeled)}")
label_counts = Counter()
for a in labeled:
    for label in a.manual_subjects:
        label_counts[label] += 1

print("\nLabel distribution:")
for label, count in label_counts.most_common():
    print(f"  {count:4d} | {label}")