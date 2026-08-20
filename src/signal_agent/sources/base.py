from dataclasses import dataclass
from datetime import date
from typing import Iterable, Protocol


@dataclass
class JobPosting:
    company_name: str
    job_title: str
    job_url: str
    company_li_url: str | None = None
    job_location: str | None = None
    job_posted_at: date | None = None
    raw_description: str | None = None


class JobSource(Protocol):
    """A source that yields job postings for a given search query.

    Implementations wrap a specific aggregator (Apify actor, JSearch/RapidAPI,
    etc.) and are responsible for mapping that API's response into JobPosting.
    """

    def fetch(self, query: str, location: str | None = None) -> Iterable[JobPosting]:
        ...
