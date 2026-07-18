import sqlite3
from pathlib import Path

# Using the same BASE_DIR logic as config.py, to guarantee we're looking
# at the exact same file the app uses
BASE_DIR = Path(__file__).resolve().parent
db_path = BASE_DIR / "examsense.db"

print("Looking at:", db_path)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute("SELECT id, title, entities FROM articles WHERE cleaned = 1 LIMIT 5")
rows = cursor.fetchall()

for row in rows:
    article_id, title, entities = row
    print(f"id={article_id} | entities repr: {repr(entities)[:100]} | title: {title[:40]}")

conn.close()