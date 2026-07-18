from backend.database.connection import SessionLocal
from backend.database.models import Article

db = SessionLocal()
articles = db.query(Article).all()
db.close()

quote_chars = ["'", "’", "‘", '"']

for a in articles:
    orgs = (a.entities or {}).get("organizations", [])
    for org in orgs:
        if "Reserve Bank" in org and any(q in org for q in quote_chars):
            print(repr(org))