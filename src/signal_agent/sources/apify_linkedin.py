from datetime import date, datetime
from typing import Any, Iterable

import requests

from signal_agent.sources.base import JobPosting

APIFY_RUN_SYNC_URL = "https://api.apify.com/v2/acts/{actor_id}/run-sync-get-dataset-items"


class ApifyLinkedInJobsSource:
    """Fetches LinkedIn job postings via an Apify actor (job listings only,
    not engagement data). Actor input fields vary by actor version, so this
    passes a conservative set of common parameters and parses the dataset
    items defensively across the common field-name variants.
    """

    def __init__(self, api_token: str, actor_id: str, timeout_seconds: int = 120):
        self.api_token = api_token
        self.actor_id = actor_id
        self.timeout_seconds = timeout_seconds

    def fetch(self, query: str, location: str | None = None) -> Iterable[JobPosting]:
        url = APIFY_RUN_SYNC_URL.format(actor_id=self.actor_id)
        payload = {
            "title": query,
            "location": location or "",
        }
        response = requests.post(
            url,
            params={"token": self.api_token},
            json=payload,
            timeout=self.timeout_seconds,
        )
        response.raise_for_status()
        for item in response.json():
            posting = _parse_item(item)
            if posting is not None:
                yield posting


def _parse_item(item: dict[str, Any]) -> JobPosting | None:
    job_url = item.get("jobUrl") or item.get("link") or item.get("url")
    company_name = item.get("companyName") or item.get("company")
    job_title = item.get("title") or item.get("jobTitle")
    if not (job_url and company_name and job_title):
        return None

    return JobPosting(
        company_name=company_name,
        job_title=job_title,
        job_url=job_url,
        company_li_url=item.get("companyUrl") or item.get("companyLinkedinUrl"),
        job_location=item.get("location") or item.get("jobLocation"),
        job_posted_at=_parse_date(item.get("postedAt") or item.get("postedDate")),
        raw_description=item.get("descriptionText") or item.get("description"),
    )


def _parse_date(value: Any) -> date | None:
    if not value:
        return None
    if isinstance(value, date):
        return value
    for fmt in ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%S.%fZ", "%Y-%m-%dT%H:%M:%SZ"):
        try:
            return datetime.strptime(str(value), fmt).date()
        except ValueError:
            continue
    return None
