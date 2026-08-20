from sqlalchemy.orm import Session, sessionmaker

from signal_agent.models import JobSignal
from signal_agent.sources.base import JobSource
from signal_agent.taxonomy import DEFAULT_TAXONOMY, match_keyword


def collect(
    session_factory: sessionmaker[Session],
    sources: list[JobSource],
    query: str,
    location: str | None = None,
    taxonomy: dict[str, list[str]] = DEFAULT_TAXONOMY,
) -> int:
    """Fetch postings from each source, keep only ones matching the support
    hiring taxonomy, and upsert new ones into job_signals (deduped by job_url).

    Returns the number of new signals inserted.
    """
    inserted = 0
    with session_factory() as session:
        for source in sources:
            for posting in source.fetch(query, location):
                haystack = f"{posting.job_title}\n{posting.raw_description or ''}"
                matched = match_keyword(haystack, taxonomy)
                if matched is None:
                    continue

                already_exists = (
                    session.query(JobSignal)
                    .filter_by(job_url=posting.job_url)
                    .first()
                    is not None
                )
                if already_exists:
                    continue

                session.add(
                    JobSignal(
                        company_name=posting.company_name,
                        company_li_url=posting.company_li_url,
                        job_title=posting.job_title,
                        job_location=posting.job_location,
                        job_posted_at=posting.job_posted_at,
                        job_url=posting.job_url,
                        raw_description=posting.raw_description,
                        matched_keyword=matched,
                        status="new",
                    )
                )
                inserted += 1
        session.commit()
    return inserted
