"""
labeler.py — Interactive CLI for manually labeling articles by subject.

Run it, label as many as you want, then quit anytime with 'q' — your
progress is saved after each article, so you can resume later without
losing anything.
"""

from sqlalchemy.orm import Session
from backend.database.connection import SessionLocal
from backend.database.models import Article
# Keyword hints per category — used only to SUGGEST labels, not to
# decide them automatically. You always have final say.
CATEGORY_KEYWORDS = {
    "Economy and Finance": ["gdp", "economy", "inflation", "fiscal", "trade deficit", "market", "stock", "investment", "crore", "lakh"],
    "Banking and Monetary Policy": ["rbi", "repo rate", "bank", "monetary policy", "crr", "slr", "interest rate", "nbfc"],
    "Polity and Governance": ["parliament", "ministry", "government", "cabinet", "policy", "bill", "act", "governor", "president", "prime minister", "supreme court", "high court"],
    "History and Culture": ["history", "heritage", "culture", "monument", "festival", "tradition", "archaeological"],
    "Geography and Environment": ["forest", "river", "mountain", "climate", "geography", "mining", "coal", "wetland"],
    "Science and Technology": ["isro", "satellite", "technology", "ai", "artificial intelligence", "research", "innovation", "digital", "app", "software"],
    "Defence and Security": ["army", "navy", "air force", "defence", "military", "security", "border", "missile", "terrorist"],
    "Sports": ["cricket", "football", "olympics", "tournament", "match", "player", "medal", "championship"],
    "Awards and Honours": ["award", "honour", "prize", "recognition", "medal of honor"],
    "International Relations": ["bilateral", "summit", "foreign", "diplomatic", "embassy", "united nations", "trade agreement", "visit"],
    "Government Schemes": ["yojana", "scheme", "pm kisan", "ayushman", "mgnrega", "subsidy", "welfare"],
    "Environment and Ecology": ["wildlife", "biodiversity", "pollution", "conservation", "endangered", "ecosystem", "environmental clearance"],
}


def suggest_categories(title: str, body: str) -> list:
    """
    Suggests likely categories by counting keyword hits per category.
    Returns categories with at least 1 hit, sorted by hit count
    (most likely first). This is just a starting guess — you confirm
    or correct it.
    """
    combined = (title + " " + body).lower()
    scores = {}

    for category, keywords in CATEGORY_KEYWORDS.items():
        hits = sum(1 for kw in keywords if kw in combined)
        if hits > 0:
            scores[category] = hits

    # Sort by hit count, descending
    sorted_categories = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return [cat for cat, _ in sorted_categories[:3]]  # top 3 guesses max

SUBJECT_CATEGORIES = [
    "Economy and Finance",
    "Banking and Monetary Policy",
    "Polity and Governance",
    "History and Culture",
    "Geography and Environment",
    "Science and Technology",
    "Defence and Security",
    "Sports",
    "Awards and Honours",
    "International Relations",
    "Government Schemes",
    "Environment and Ecology",
]


def print_categories():
    print("\nSubject categories:")
    for i, cat in enumerate(SUBJECT_CATEGORIES, start=1):
        print(f"  {i}. {cat}")


def label_articles():
    db: Session = SessionLocal()

    # Only show articles that haven't been labeled yet — same "only
    # touch what's new" pattern as every other module today
    articles = (
        db.query(Article)
        .filter(Article.cleaned == True)  # noqa: E712
        .filter((Article.manual_subjects == None) | (Article.manual_subjects == []))  # noqa: E711
        .all()
    )

    total_remaining = len(articles)
    print(f"\n{total_remaining} articles left to label. Type 'q' anytime to stop and save progress.\n")

    labeled_count = 0

    for article in articles:
        print("=" * 70)
        print(f"TITLE: {article.title}")
        print(f"SOURCE: {article.source}")
        print()
        print(f"BODY (first 400 chars): {article.body[:400]}...")

        suggestions = suggest_categories(article.title, article.body)
        print_categories()

        if suggestions:
            suggestion_numbers = [SUBJECT_CATEGORIES.index(s) + 1 for s in suggestions]
            suggestion_str = ", ".join(f"{n} ({SUBJECT_CATEGORIES[n-1]})" for n in suggestion_numbers)
            print(f"\nSUGGESTED: {suggestion_str}")
            prompt = "Press Enter to accept, type new numbers to override, or 'q' to quit: "
        else:
            print("\nNo suggestion available for this one.")
            prompt = "Enter category numbers (comma-separated), or 'q' to quit: "

        user_input = input(f"\n{prompt}").strip()

        if user_input.lower() == "q":
            break

        if user_input == "" and suggestions:
            # Empty input = accept the suggestion as-is
            chosen_labels = suggestions
        else:
            try:
                chosen_numbers = [int(n.strip()) for n in user_input.split(",") if n.strip()]
                chosen_labels = [SUBJECT_CATEGORIES[n - 1] for n in chosen_numbers if 1 <= n <= 12]
            except (ValueError, IndexError):
                print("Invalid input — skipping this article. It'll show up again next run.")
                continue

        if not chosen_labels:
            print("No valid categories selected — skipping.")
            continue

        article.manual_subjects = chosen_labels
        db.commit()  # save immediately, same incremental-save lesson from Module 1
        labeled_count += 1
        print(f"Saved: {chosen_labels}")

    db.close()
    print(f"\n=== Session complete. Labeled {labeled_count} articles this run. ===")


if __name__ == "__main__":
    label_articles()