# Signal Agent — job posting signal collector

Detects companies actively hiring for customer support roles (an intent
signal: "this company has a support pain point right now"), so outreach can
reference a specific, timely fact instead of a cold pitch.

This repo currently implements **Step 1** end-to-end. Steps 2 and 3 are
sketched in the schema and models so the pipeline can grow into them without
a rewrite.

## Architecture

1. **Job posting signal collector** (implemented) — pull job postings from
   an aggregator, filter to ones matching a support-hiring keyword taxonomy,
   dedupe, and store as `job_signals` rows with `status='new'`.
2. **Resolve company → crawl their site** (schema only) — resolve each
   signal's company to a domain, crawl their public marketing site
   (`robots.txt`-respecting), and store cleaned page text + embeddings in
   `companies` / `site_pages` for later RAG use.
3. **Demo agent + outreach** (schema only) — a RAG agent scoped to one
   company's crawled content (`demo_sessions`), plus an outreach message that
   references the specific job signal and links to the live demo.

## Data sources (Step 1)

Two `JobSource` implementations are included:

- `ApifyLinkedInJobsSource` — runs an Apify actor that scrapes LinkedIn's
  public job search results (job listings only, not engagement data — a
  much lower-risk category than personal engagement scraping, but still
  subject to LinkedIn's ToS).
- `JSearchSource` — RapidAPI's JSearch, a legitimate job aggregator API
  pulling from many boards including LinkedIn-sourced listings.

Both are thin `requests` wrappers behind the `JobSource` protocol
(`src/signal_agent/sources/base.py`), so swapping in another aggregator or a
direct scraper later is a matter of adding one more implementation.

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
pip install -e .        # makes `python -m signal_agent.cli` importable
cp .env.example .env    # fill in DATABASE_URL and API keys
```

For local/dev use with sqlite (no Postgres needed):

```bash
python -m signal_agent.cli init   # creates tables at DATABASE_URL (default: sqlite:///dev.db)
```

For Postgres, run `migrations/001_init.sql` directly instead (it also
defines the `site_pages.embedding` column via pgvector, which the ORM models
don't attempt to replicate across databases).

## Running the collector

```bash
python -m signal_agent.cli run --query "customer support" --location "United States" --source apify
```

Flags default to `JOB_SEARCH_QUERY` / `JOB_SEARCH_LOCATION` from `.env` if
omitted. Pass `--source` more than once to query multiple aggregators in one
run; results are merged and deduped by `job_url`.

## Keyword taxonomy

`src/signal_agent/taxonomy.py` holds the phrase list used to decide whether
a posting counts as a support-hiring signal (customer support, customer
success, help desk, technical support). Matching is case-insensitive with
word-boundary matching (so short phrases like "csm" don't false-positive
inside unrelated words). Extend `DEFAULT_TAXONOMY` as new phrasing shows up
in real postings.

## Tests

```bash
pytest
```

Tests run against an in-memory sqlite database and a fake `JobSource`, so no
API keys or network access are required.
