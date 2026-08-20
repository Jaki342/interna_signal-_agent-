from datetime import date, datetime
from typing import Any, Iterable

import requests

from signal_agent.sources.base import JobPosting

JSEARCH_URL = "https://jsearch.p.rapidapi.com/search"
JSEARCH_HOST = "jsearch.p.rapidapi.com"


class JSearchSource:
    """Fetches job postings via the JSearch API (RapidAPI), which aggregates
    postings from many boards including LinkedIn-sourced listings.
    """

    def __init__(self, api_key: str, timeout_seconds: int = 30):
        self.api_key = api_key
        self.timeout_seconds = timeout_seconds

    def fetch(self, query: str, location: str | None = None) -> Iterable[JobPosting]:
        search_query = f"{query} in {location}" if location else query
        response = requests.get(
            JSEARCH_URL,
            headers={
                "X-RapidAPI-Key": self.api_key,
                "X-RapidAPI-Host": JSEARCH_HOST,
            },
            params={"query": search_query, "num_pages": "1"},
            timeout=self.timeout_seconds,
        )
        response.raise_for_status()
        for item in response.json().get("data", []):
            posting = _parse_item(item)
            if posting is not None:
                yield posting


def _parse_item(item: dict[str, Any]) -> JobPosting | None:
    job_url = item.get("job_apply_link") or item.get("job_google_link")
    company_name = item.get("employer_name")
    job_title = item.get("job_title")
    if not (job_url and company_name and job_title):
        return None

    location_parts = [item.get("job_city"), item.get("job_state"), item.get("job_country")]
    location = ", ".join(p for p in location_parts if p) or None

    return JobPosting(
        company_name=company_name,
        job_title=job_title,
        job_url=job_url,
        company_li_url=item.get("employer_linkedin_url"),
        job_location=location,
        job_posted_at=_parse_date(item.get("job_posted_at_datetime_utc")),
        raw_description=item.get("job_description"),
    )


def _parse_date(value: Any) -> date | None:
    if not value:
        return None
    try:
        return datetime.strptime(str(value), "%Y-%m-%dT%H:%M:%S.%fZ").date()
    except ValueError:
        try:
            return datetime.strptime(str(value), "%Y-%m-%dT%H:%M:%SZ").date()
        except ValueError:
            return None
