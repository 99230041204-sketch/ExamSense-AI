from backend.database.connection import SessionLocal
from backend.database.models import User
from datetime import date, timedelta

db = SessionLocal()

test_user = User(
    name="Test Student",
    email="test@example.com",
    target_exam="IBPS PO",
    exam_date=date.today() + timedelta(days=90),
    weak_subjects=["Banking and Monetary Policy", "Economy and Finance"],
    strong_subjects=["Polity and Governance"],
)
db.add(test_user)
db.commit()
print(f"Created test user with id={test_user.id}")
db.close()