import datetime
from collections import defaultdict
from .fetch_rss_feed import fetch_rss_feed
from .db import db


def ingest_articles(
    num_days: int = 1,
    source_url: str = "https://snownews.appspot.com/feed",
) -> dict:
    """Fetch articles from the GCP blog RSS feed and store them in Firestore.

    Articles are grouped by publication date and stored as separate documents
    in the newsletter_summaries collection, keyed by date (MM_DD_YYYY).

    Args:
        num_days: Number of past days to include articles from. 1 = yesterday only, 7 = past week.
        source_url: The RSS feed URL. Defaults to the GCP blog feed.

    Returns:
        A dict with the number of articles ingested and the Firestore document IDs written.
    """
    result = fetch_rss_feed(source_url=source_url, num_days=num_days)
    articles = result["entries"]

    if not articles:
        return {"num_articles": 0, "message": "No articles found for the specified period."}

    by_date = defaultdict(list)
    for article in articles:
        date_key = article.pop("date_key")
        by_date[date_key].append(article)

    document_ids = []
    errors = []
    for doc_id, day_articles in by_date.items():
        doc_data = {
            "articles": day_articles,
            "timestamp": datetime.datetime.now().isoformat(timespec="seconds"),
        }
        try:
            db.collection("newsletter_summaries").document(doc_id).set(doc_data)
            document_ids.append(doc_id)
        except Exception as e:
            errors.append(f"{doc_id}: {e}")

    if errors:
        return {
            "num_articles": len(articles),
            "document_ids": document_ids,
            "errors": errors,
            "message": f"Ingested {len(articles)} articles but {len(errors)} write(s) failed.",
        }

    return {
        "num_articles": len(articles),
        "document_ids": document_ids,
        "message": f"Successfully ingested {len(articles)} articles across {len(document_ids)} day(s).",
    }
