import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    database_url: str
    apify_api_token: str | None
    apify_linkedin_jobs_actor_id: str
    rapidapi_jsearch_key: str | None
    default_query: str
    default_location: str


def load_settings() -> Settings:
    return Settings(
        database_url=os.environ.get("DATABASE_URL", "sqlite:///dev.db"),
        apify_api_token=os.environ.get("APIFY_API_TOKEN") or None,
        apify_linkedin_jobs_actor_id=os.environ.get(
            "APIFY_LINKEDIN_JOBS_ACTOR_ID", "curious_coder~linkedin-jobs-scraper"
        ),
        rapidapi_jsearch_key=os.environ.get("RAPIDAPI_JSEARCH_KEY") or None,
        default_query=os.environ.get("JOB_SEARCH_QUERY", "customer support"),
        default_location=os.environ.get("JOB_SEARCH_LOCATION", "United States"),
    )
