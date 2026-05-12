import datetime
from .db import db


def read_firestore(collection: str, document_id: str) -> dict:
    """Read a single document from a Firestore collection.

    Args:
        collection: The Firestore collection name (e.g. 'newsletter_summaries').
        document_id: The document ID to retrieve (e.g. '05_06_2026' for a date-based ID).

    Returns:
        A dict with 'found' (bool) and 'data' (the document contents) if found,
        or 'message' if not found.
    """
    try:
        doc = db.collection(collection).document(document_id).get()
        if doc.exists:
            return {"found": True, "data": doc.to_dict()}
        return {"found": False, "message": f"No document found: {collection}/{document_id}"}
    except Exception as e:
        return {"found": False, "message": f"Error reading Firestore: {e}"}


def read_firestore_range(collection: str, num_days: int = 1) -> dict:
    """Read documents from a Firestore collection for a range of recent dates.

    Reads one document per day for the past num_days days, using MM_DD_YYYY
    formatted document IDs. This avoids multiple sequential tool calls for
    weekly newsletters.

    Args:
        collection: The Firestore collection name (e.g. 'newsletter_summaries').
        num_days: Number of past days to read. 1 = yesterday only, 7 = past week.

    Returns:
        A dict with 'num_days_found', 'total_articles', and 'all_articles' (a flat
        list of all articles across all days), plus 'days_missing' listing any
        dates with no data.
    """
    today = datetime.date.today()
    all_articles = []
    days_missing = []

    for i in range(1, num_days + 1):
        target_date = today - datetime.timedelta(days=i)
        doc_id = target_date.strftime("%m_%d_%Y")
        try:
            doc = db.collection(collection).document(doc_id).get()
            if doc.exists:
                data = doc.to_dict()
                articles = data.get("articles", [])
                all_articles.extend(articles)
            else:
                days_missing.append(doc_id)
        except Exception:
            days_missing.append(doc_id)

    return {
        "num_days_found": num_days - len(days_missing),
        "total_articles": len(all_articles),
        "all_articles": all_articles,
        "days_missing": days_missing,
    }
