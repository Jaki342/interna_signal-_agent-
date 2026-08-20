from typing import Iterable

from signal_agent.db import init_db, make_engine, make_session_factory
from signal_agent.models import JobSignal
from signal_agent.pipeline import collect
from signal_agent.sources.base import JobPosting


class FakeSource:
    def __init__(self, postings: list[JobPosting]):
        self._postings = postings

    def fetch(self, query: str, location: str | None = None) -> Iterable[JobPosting]:
        return iter(self._postings)


def make_session_factory_for_test():
    engine = make_engine("sqlite://")
    init_db(engine)
    return make_session_factory(engine)


def test_collect_inserts_only_matching_postings():
    session_factory = make_session_factory_for_test()
    source = FakeSource(
        [
            JobPosting(
                company_name="Acme Co",
                job_title="Customer Support Specialist",
                job_url="https://example.com/jobs/1",
            ),
            JobPosting(
                company_name="Acme Co",
                job_title="Senior Backend Engineer",
                job_url="https://example.com/jobs/2",
            ),
        ]
    )

    inserted = collect(session_factory, [source], query="customer support")

    assert inserted == 1
    with session_factory() as session:
        signals = session.query(JobSignal).all()
        assert len(signals) == 1
        assert signals[0].job_url == "https://example.com/jobs/1"
        assert signals[0].matched_keyword == "customer support"
        assert signals[0].status == "new"


def test_collect_dedupes_by_job_url_across_runs():
    session_factory = make_session_factory_for_test()
    posting = JobPosting(
        company_name="Acme Co",
        job_title="Help Desk Technician",
        job_url="https://example.com/jobs/3",
    )
    source = FakeSource([posting])

    first_run = collect(session_factory, [source], query="help desk")
    second_run = collect(session_factory, [source], query="help desk")

    assert first_run == 1
    assert second_run == 0
    with session_factory() as session:
        assert session.query(JobSignal).count() == 1


def test_collect_merges_multiple_sources():
    session_factory = make_session_factory_for_test()
    source_a = FakeSource(
        [
            JobPosting(
                company_name="Acme Co",
                job_title="Customer Success Manager",
                job_url="https://example.com/jobs/4",
            )
        ]
    )
    source_b = FakeSource(
        [
            JobPosting(
                company_name="Beta Inc",
                job_title="Technical Support Engineer",
                job_url="https://example.com/jobs/5",
            )
        ]
    )

    inserted = collect(session_factory, [source_a, source_b], query="support")

    assert inserted == 2
