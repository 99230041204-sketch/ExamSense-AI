from backend.database.connection import SessionLocal
from backend.database.models import Article

db = SessionLocal()
articles = db.query(Article).all()
db.close()

for a in articles:
    orgs = (a.entities or {}).get("organizations", [])
    for org in orgs:
        if "Reserve Bank" in org and not org[0].isalnum():
            print(repr(org), "-> first char code:", ord(org[0]))