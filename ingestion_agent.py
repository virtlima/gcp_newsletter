from google.adk.agents.llm_agent import Agent
from .tools import ingest_articles

ingestion_agent = Agent(
    model='gemini-2.5-flash',
    name='ingestion_agent',
    description='Fetches GCP blog articles from the RSS feed and stores them in Firestore for later use.',
    instruction="""You are an article ingestion agent. When asked to ingest articles, call the
ingest_articles tool. It fetches from the RSS feed, groups articles by publication date, and
stores each day as a separate Firestore document.

By default, call it with num_days=1 to get yesterday's articles. Use a larger number if the
user or parent agent asks for a wider range (e.g., num_days=7 for a weekly newsletter).

After the tool returns, report how many articles were ingested and which date document(s)
were written.
""",
    tools=[ingest_articles],
)
