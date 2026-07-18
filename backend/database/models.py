from sqlalchemy import Column, Integer, String, Text, Boolean, Float, Date, DateTime, JSON
from sqlalchemy.sql import func
from backend.database.connection import Base
from sqlalchemy import (
    Column, Integer, String, Text, Boolean, Float, Date, DateTime, JSON, ForeignKey
)
from sqlalchemy.orm import relationship

class Article(Base):
    __tablename__ = "articles"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(Text, nullable=False)
    body = Column(Text, nullable=False)
    source = Column(String(100), nullable=False)
    url = Column(Text, unique=True, nullable=False, index=True)  # unique -> used for de-dup
    published_date = Column(Date, nullable=True)

    # These stay empty until later modules run — defined now so we don't
    # need a migration every time we add a module
    cleaned = Column(Boolean, default=False)
    entities_extracted = Column(Boolean, default=False)
    subjects = Column(JSON, default=list)          # Module 4 — model's predicted categories
    manual_subjects = Column(JSON, default=list)    # ground-truth labels, set by YOU for training
    subjects_classified = Column(Boolean, default=False)   # Module 4

    entities = Column(JSON, default=dict)
    importance_level = Column(String(20), nullable=True)
    ssc_score = Column(Float, nullable=True)
    ibps_score = Column(Float, nullable=True)
    upsc_score = Column(Float, nullable=True)
    explainability = Column(Text, nullable=True)
    syllabus_topics = Column(JSON, default=list)
    revision_package = Column(JSON, default=list)
    revision_package_linked = Column(Boolean, default=False)
    similar_questions = Column(JSON, default=list)
    questions_linked = Column(Boolean, default=False)
    graph_inserted = Column(Boolean, default=False)
    generated_mcqs = Column(JSON, default=list)
    mcqs_generated = Column(Boolean, default=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    email = Column(String(100), unique=True, nullable=False)
    target_exam = Column(String(50))
    exam_date = Column(Date, nullable=True)
    weak_subjects = Column(JSON, default=list)
    strong_subjects = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    question_text = Column(Text, nullable=False)
    option_a = Column(Text)
    option_b = Column(Text)
    option_c = Column(Text)
    option_d = Column(Text)
    correct_option = Column(String(1))
    exam_name = Column(String(50))
    year = Column(Integer, nullable=True)
    subject = Column(String(100))
    source = Column(String(50))
    article_id = Column(Integer, ForeignKey("articles.id"), nullable=True)

    article = relationship("Article")


class QuizResult(Base):
    __tablename__ = "quiz_results"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    question_id = Column(Integer, ForeignKey("questions.id"))
    selected_option = Column(String(1))
    is_correct = Column(Boolean)
    time_taken = Column(Integer)
    attempted_at = Column(DateTime(timezone=True), server_default=func.now())


class RevisionSchedule(Base):
    __tablename__ = "revision_schedule"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    article_id = Column(Integer, ForeignKey("articles.id"))
    scheduled_date = Column(Date)
    completed = Column(Boolean, default=False)
    revision_number = Column(Integer)

class ReadHistory(Base):
    __tablename__ = "read_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    article_id = Column(Integer, ForeignKey("articles.id"))
    read_at = Column(DateTime(timezone=True), server_default=func.now())

class Bookmark(Base):
    __tablename__ = "bookmarks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    article_id = Column(Integer, ForeignKey("articles.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    message = Column(Text, nullable=False)
    notification_type = Column(String(50))  # "critical_article" or "revision_due"
    related_article_id = Column(Integer, ForeignKey("articles.id"), nullable=True)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())