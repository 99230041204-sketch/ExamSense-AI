"""
classifier_v2.py — MODULE 4 (v2): Trained multi-label classifier

Replaces the original zero-shot classifier with a real trained model,
using Sentence-BERT embeddings + logistic regression, trained on our
cleaned manual_subjects labels (247 examples).
"""

import logging
import pickle
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.multiclass import OneVsRestClassifier
from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.model_selection import train_test_split

from backend.database.connection import SessionLocal
from backend.database.models import Article

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("classifier_v2")

BASE_DIR = Path(__file__).resolve().parent.parent.parent
MODEL_PATH = BASE_DIR / "models" / "classifier" / "topic_classifier.pkl"
MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)

_embedding_model = None

def _get_embedding_model():
    global _embedding_model
    if _embedding_model is None:
        _embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
    return _embedding_model


def load_training_data():
    """Pulls all manually-labeled articles for training."""
    db = SessionLocal()
    articles = db.query(Article).filter(Article.manual_subjects != None).all()
    db.close()

    texts, labels = [], []
    for a in articles:
        if a.manual_subjects:
            text = f"{a.title}. {a.body}"[:1000]
            texts.append(text)
            labels.append(a.manual_subjects)

    return texts, labels


def train_classifier():
    """Trains and saves the multi-label classifier."""
    logger.info("Loading training data...")
    texts, labels = load_training_data()
    logger.info(f"Training on {len(texts)} labeled examples")

    model = _get_embedding_model()
    logger.info("Encoding texts into embeddings...")
    X = model.encode(texts, show_progress_bar=True)

    mlb = MultiLabelBinarizer()
    y = mlb.fit_transform(labels)

    logger.info(f"Training classifier across {len(mlb.classes_)} categories: {list(mlb.classes_)}")

    classifier = OneVsRestClassifier(LogisticRegression(max_iter=1000, class_weight="balanced"))
    classifier.fit(X, y)

    with open(MODEL_PATH, "wb") as f:
        pickle.dump({"classifier": classifier, "label_binarizer": mlb}, f)

    logger.info(f"Model saved to {MODEL_PATH}")
    return classifier, mlb
def load_classifier():
    with open(MODEL_PATH, "rb") as f:
        data = pickle.load(f)
    return data["classifier"], data["label_binarizer"]


_classifier = None
_label_binarizer = None

def predict_subjects(title: str, body: str, min_score: float = 0.3, relative_gap: float = 0.7) -> list:
    """
    Predicts subject categories. Always keeps the top prediction; only
    keeps additional categories if their probability is both above
    min_score AND within relative_gap of the top score — same
    calibration approach that fixed similar over-prediction issues in
    the original zero-shot classifier.
    """
    global _classifier, _label_binarizer
    if _classifier is None:
        _classifier, _label_binarizer = load_classifier()

    model = _get_embedding_model()
    text = f"{title}. {body}"[:1000]
    embedding = model.encode([text])

    probabilities = _classifier.predict_proba(embedding)[0]
    ranked = sorted(zip(_label_binarizer.classes_, probabilities), key=lambda x: -x[1])

    top_label, top_score = ranked[0]
    predicted = [top_label]

    for label, score in ranked[1:]:
        if score >= min_score and score >= top_score * relative_gap:
            predicted.append(label)

    return predicted

if __name__ == "__main__":
    train_classifier()