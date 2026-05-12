# GCP Newsletter Agent

A multi-agent system built with [Google Agent Development Kit (ADK)](https://google.github.io/adk-docs/) that generates personalized newsletters from recent Google Cloud blog articles.

## What It Does

- Fetches articles from the GCP blog RSS feed
- Summarizes and stores them in Firestore
- Generates a formatted newsletter with top picks and recommendations
- Supports daily and weekly time periods
- Optionally tailors recommendations by persona (e.g., CXO, Developer) and topic (e.g., AI/ML, Security)

## Architecture

```
root_agent (Gemini 2.5 Flash)
├── read_firestore          # Read cached articles from Firestore
├── read_firestore_range    # Batch read multiple days at once
└── ingestion_agent         # Sub-agent for fetching + storing articles
    └── ingest_articles     # Fetches RSS feed, groups by date, writes to Firestore
```

### Project Structure

```
gcp_newsletter/
├── agent.py                # Root agent definition and instructions
├── ingestion_agent.py      # Ingestion sub-agent definition
├── __init__.py
├── requirements.txt
├── .env                    # Environment variables (git-ignored)
└── tools/
    ├── db.py               # Shared Firestore client initialization
    ├── fetch_rss_feed.py   # RSS feed parser
    ├── firestore_tools.py  # Firestore read operations
    └── ingest_articles.py  # Article ingestion pipeline
```

## Prerequisites

- Python 3.12+
- A GCP project with the following enabled:
  - [Vertex AI API](https://console.cloud.google.com/apis/library/aiplatform.googleapis.com)
  - [Cloud Firestore](https://console.cloud.google.com/firestore) (Native mode)
- Application Default Credentials configured (`gcloud auth application-default login`)

## Setup

1. **Clone and create a virtual environment**

   ```bash
   cd gcp_newsletter
   python3 -m venv .venv
   source .venv/bin/activate
   python3 -m ensurepip --upgrade
   ```

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**

   Create a `.env` file:

   ```
   GOOGLE_GENAI_USE_VERTEXAI=1
   GOOGLE_CLOUD_PROJECT=<your-project-id>
   GOOGLE_CLOUD_LOCATION=us-central1
   ```

4. **Run locally with ADK**

   ```bash
   adk web
   ```

## Deploy to Agent Engine

```bash
adk deploy agent_engine gcp_newsletter \
  --display_name "GCP Newsletter" \
  --region us-central1
```

### Tracing

Tracing is enabled via environment variables in `.env`:

| Variable | Purpose |
|---|---|
| `GOOGLE_CLOUD_AGENT_ENGINE_ENABLE_TELEMETRY=true` | Enables agent traces and logs |
| `OTEL_SEMCONV_STABILITY_OPT_IN=gen_ai_latest_experimental` | Latest GenAI semantic conventions |
| `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=true` | Logs prompts and responses |

View traces in the Cloud console: **Agent Platform > Deployments > [instance] > Traces**.

Requires enabling the [Telemetry API](https://console.cloud.google.com/apis/library/telemetry.googleapis.com) and [Logging API](https://console.cloud.google.com/apis/library/logging.googleapis.com).

## Usage

Example prompts:

- `"Generate a daily newsletter"` -- yesterday's articles
- `"Generate a weekly newsletter"` -- past 7 days
- `"Generate a newsletter for a CXO interested in AI/ML"` -- personalized recommendations
- `"Ingest articles for the past 3 days"` -- fetch and store without generating

## Data Model

Articles are stored in the `newsletter_summaries` Firestore collection with date-based document IDs (`MM_DD_YYYY`):

```json
{
  "articles": [
    {
      "title": "Article Title",
      "link": "https://...",
      "published": "Mon, 12 May 2026 00:00:00 GMT",
      "summary": "Article description from RSS feed"
    }
  ],
  "timestamp": "2026-05-12T10:30:00"
}
```
