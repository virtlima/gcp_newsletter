import datetime
import feedparser


def fetch_rss_feed(
    source_url: str = "https://snownews.appspot.com/feed",
    num_days: int = 1,
) -> dict:
    """Fetch and parse an RSS feed, returning entries published within the last num_days days.

    Args:
        source_url: The RSS feed URL. Defaults to the GCP blog feed.
        num_days: Number of past days to include articles from. 1 = yesterday only, 7 = past week.

    Returns:
        A dict with num_entries and a list of entries (title, link, published, summary).
        Each entry also has a 'date_key' in MM_DD_YYYY format for Firestore document IDs.
    """
    feed = feedparser.parse(source_url)

    cutoff_date = datetime.date.today() - datetime.timedelta(days=num_days)
    entries = []

    for entry in feed.entries:
        if not entry.get("published_parsed"):
            continue
        published_date = datetime.datetime(*entry.published_parsed[:6]).date()
        if published_date >= cutoff_date:
            entries.append({
                "title": entry.title,
                "link": entry.link,
                "published": entry.published,
                "summary": entry.get("summary", ""),
                "date_key": published_date.strftime("%m_%d_%Y"),
            })

    return {
        "num_entries": len(entries),
        "entries": entries,
    }
