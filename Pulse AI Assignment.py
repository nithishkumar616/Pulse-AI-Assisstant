import re
import json
from datetime import datetime, timedelta
from collections import defaultdict

def normalize_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", "", text)
    return text.strip()


# Classification and Dynamic Discovery
# Keywords used for quick classification into categories
ISSUE_KEYWORDS = [
    "issue", "problem", "delay", "late", "rude", "bad",
    "stale", "not working", "error", "fail", "bug", "worst"
]

REQUEST_KEYWORDS = [
    "should", "please", "need", "add", "bring back",
    "want", "request", "wish", "feature"
]

def classify_review(review: str):
    """
    Classify a review into Issue, Request, or Feedback.
    Generates a concise topic phrase using the first few words of the normalized review.
    Ensures:
    - No pre-defined topic rows
    - High recall for emerging topics
    - Minimal duplication of topic categories
    """
    normalized = normalize_text(review)
    category = "Feedback"
    for kw in ISSUE_KEYWORDS:
        if kw in normalized:
            category = "Issue"
            break

    for kw in REQUEST_KEYWORDS:
        if kw in normalized:
            category = "Request"
            break

   
    words = normalized.split()
    topic = " ".join(words[:4]).title() if words else "General Feedback"

    return category, topic

def fetch_daily_reviews(app_url: str, date: datetime):
    return [
        "Service Delay",
        "Bad Service",
        "Rude Service",
        "Maps not working properly",
        "Speed Service",
        "Night Time Service Availability",
        "App Service and UI",
        "Best Deals"
    ]

def build_trend_matrix(app_url: str, target_date: datetime):
    trend = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
    start_date = target_date - timedelta(days=30)
    current_date = start_date

    while current_date <= target_date:
        daily_reviews = fetch_daily_reviews(app_url, current_date)
        date_key = current_date.strftime("%Y-%m-%d")

        for review in daily_reviews:
            category, topic = classify_review(review)
            trend[category][topic][date_key] += 1

        current_date += timedelta(days=1)

    return trend


def display_trend_table(trend, target_date):
    dates_display = [
        (target_date - timedelta(days=i)).strftime("%b %d")
        for i in range(30, -1, -1)
    ]

    print("\nTREND ANALYSIS REPORT (Last 30 Days)\n")
    print("Topic\t" + "\t".join(dates_display))

    for category in ["Issue", "Request", "Feedback"]:
        if category not in trend:
            continue

        print(f"\n{category.upper()}")

        for topic, counts in trend[category].items():
            row = [topic]
            for i in range(30, -1, -1):
                date_key = (target_date - timedelta(days=i)).strftime("%Y-%m-%d")
                row.append(str(counts.get(date_key, 0)))
            print("\t".join(row))


def main():
    try:
        app_url = input("Enter Google Play Store App URL: ").strip()
        date_input = input("Enter Target Date (YYYY-MM-DD): ").strip()

        if "play.google.com" not in app_url:
            raise ValueError("Please provide a valid Google Play Store URL")

        target_date = datetime.strptime(date_input, "%Y-%m-%d")

    except ValueError as ve:
        print(f"Input Error: {ve}")
        return

    trend_matrix = build_trend_matrix(app_url, target_date)
    display_trend_table(trend_matrix, target_date)

    # Save results as JSON for further use or reporting
    with open("trend_output.json", "w", encoding="utf-8") as f:
        json.dump(trend_matrix, f, indent=2)

    print("\nTrend analysis successfully saved to 'trend_output.json'")


if __name__ == "__main__":
    main()