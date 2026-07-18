"""
relabel_review.py — Quick review tool to clean up contaminated labels
from the original manual labeling session (Science and Tech, Polity
categories specifically showed heavy false-positive contamination).
"""

from backend.database.connection import SessionLocal
from backend.database.models import Article

CATEGORY_TO_REVIEW = "Science and Technology"  # change this to review a different category


def review_category(category: str):
    db = SessionLocal()
    articles = (
        db.query(Article)
        .filter(Article.manual_subjects.contains([category]))
        .all()
    )

    print(f"\n{len(articles)} articles labeled '{category}'. Confirm (Enter) or reject (n):\n")

    removed_count = 0
    for article in articles:
        print("=" * 70)
        print(f"TITLE: {article.title}")
        print(f"BODY (first 200 chars): {article.body[:200]}...")

        answer = input(f"\nIs '{category}' correct for this article? [Enter=yes, n=no, q=quit]: ").strip().lower()

        if answer == "q":
            break
        if answer == "n":
            updated_labels = [s for s in article.manual_subjects if s != category]
            article.manual_subjects = updated_labels
            db.commit()
            removed_count += 1
            print(f"Removed '{category}' from this article.")

    db.close()
    print(f"\n=== Done. Removed '{category}' from {removed_count} articles. ===")

# Words that strongly signal an article is NOT Science and Technology,
# regardless of what it was originally labeled — used to auto-flag
# obvious mislabels before asking for manual review
STRONG_NEGATIVE_SIGNALS = {
    "Science and Technology": [
        "death toll", "crash", "killed", "gas leak", "accident", "died",
        "helpline", "women", "diplomatic", "dialogue", "complaint",
        "wedding party", "hotel room",
    ],
}


def review_category(category: str):
    db = SessionLocal()
    articles = (
        db.query(Article)
        .filter(Article.manual_subjects != None)
        .filter(Article.manual_subjects != [])
        .all()
    )
    articles = [a for a in articles if category in (a.manual_subjects or [])]

    negative_signals = STRONG_NEGATIVE_SIGNALS.get(category, [])
    auto_flagged = []
    needs_review = []

    for article in articles:
        combined_text = (article.title + " " + article.body[:300]).lower()
        if any(signal in combined_text for signal in negative_signals):
            auto_flagged.append(article)
        else:
            needs_review.append(article)

    print(f"\n{len(articles)} articles labeled '{category}' total.")
    print(f"{len(auto_flagged)} auto-flagged as likely wrong (strong negative keyword match).")
    print(f"{len(needs_review)} need manual review.\n")

    # Show auto-flagged ones for a quick confirm-all, since these are high-confidence rejects
    print("=== Auto-flagged likely-wrong articles (quick review) ===")
    removed_count = 0
    for article in auto_flagged:
        print(f"\n{article.title[:80]}")
        answer = input("Remove this label? [Enter=yes remove, k=keep, q=quit]: ").strip().lower()
        if answer == "q":
            db.close()
            print(f"\nStopped early. Removed {removed_count} so far.")
            return
        if answer != "k":
            article.manual_subjects = [s for s in article.manual_subjects if s != category]
            db.commit()
            removed_count += 1

    print(f"\n=== Auto-flag pass done. Removed {removed_count}. Now reviewing the rest normally. ===\n")

    for article in needs_review:
        print("=" * 70)
        print(f"TITLE: {article.title}")
        print(f"BODY (first 200 chars): {article.body[:200]}...")
        answer = input(f"\nIs '{category}' correct? [Enter=yes, n=no, q=quit]: ").strip().lower()
        if answer == "q":
            break
        if answer == "n":
            article.manual_subjects = [s for s in article.manual_subjects if s != category]
            db.commit()
            removed_count += 1

    db.close()
    print(f"\n=== Done. Removed '{category}' from {removed_count} articles total. ===")
def review_cooccurring(category_a: str, category_b: str):
    """
    Reviews only articles labeled with BOTH categories — used when we've
    identified that one category is likely a false co-tag riding along
    with another (e.g. 'Science and Technology' bundled with 'Polity and
    Governance' 89.9% of the time, per our co-occurrence check).
    """
    db = SessionLocal()
    articles = db.query(Article).filter(Article.manual_subjects != None).all()
    articles = [
        a for a in articles
        if category_a in (a.manual_subjects or []) and category_b in (a.manual_subjects or [])
    ]

    print(f"\n{len(articles)} articles labeled with BOTH '{category_a}' and '{category_b}'.")
    print(f"Reviewing whether '{category_a}' genuinely applies to each.\n")

    removed_count = 0
    for article in articles:
        print("=" * 70)
        print(f"TITLE: {article.title}")
        print(f"BODY (first 200 chars): {article.body[:200]}...")
        answer = input(f"\nDoes '{category_a}' genuinely apply here (separate from '{category_b}')? [Enter=yes, n=no, q=quit]: ").strip().lower()
        if answer == "q":
            break
        if answer == "n":
            article.manual_subjects = [s for s in article.manual_subjects if s != category_a]
            db.commit()
            removed_count += 1

    db.close()
    print(f"\n=== Done. Removed '{category_a}' from {removed_count} articles. ===")


if __name__ == "__main__":
    review_cooccurring("Science and Technology", "Polity and Governance")
if __name__ == "__main__":
    review_category(CATEGORY_TO_REVIEW)