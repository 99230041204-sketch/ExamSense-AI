"""
manual_fix_classification.py — Manually assign categories to the small
number of articles the zero-shot classifier couldn't confidently label.
Reuses the same interactive pattern as labeler.py.
"""

from backend.database.connection import SessionLocal
from backend.database.models import Article
from backend.pipeline.classifier import SUBJECT_CATEGORIES


def print_categories():
    print("\nSubject categories:")
    for i, cat in enumerate(SUBJECT_CATEGORIES, start=1):
        print(f"  {i}. {cat}")


def fix_unclassified():
    db = SessionLocal()

    articles = (
        db.query(Article)
        .filter(Article.subjects_classified == True)  # noqa: E712
        .filter(Article.subjects == [])
        .all()
    )

    total = len(articles)
    print(f"\n{total} articles need manual categorization. Type 'q' anytime to stop and save progress.\n")

    fixed_count = 0

    for article in articles:
        print("=" * 70)
        print(f"TITLE: {article.title}")
        print(f"SOURCE: {article.source}")
        print()
        print(f"BODY (first 400 chars): {article.body[:400]}...")
        print_categories()

        user_input = input("\nEnter category numbers (comma-separated), or 'q' to quit: ").strip()

        if user_input.lower() == "q":
            break

        try:
            chosen_numbers = [int(n.strip()) for n in user_input.split(",") if n.strip()]
            chosen_labels = [SUBJECT_CATEGORIES[n - 1] for n in chosen_numbers if 1 <= n <= 12]
        except (ValueError, IndexError):
            print("Invalid input — skipping this article. It'll show up again next run.")
            continue

        if not chosen_labels:
            print("No valid categories selected — skipping.")
            continue

        article.subjects = chosen_labels
        db.commit()
        fixed_count += 1
        print(f"Saved: {chosen_labels}")

    db.close()
    print(f"\n=== Session complete. Manually fixed {fixed_count} articles this run. ===")


if __name__ == "__main__":
    fix_unclassified()