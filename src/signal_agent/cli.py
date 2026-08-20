import click

from signal_agent.config import load_settings
from signal_agent.db import init_db, make_engine, make_session_factory
from signal_agent.pipeline import collect
from signal_agent.sources.apify_linkedin import ApifyLinkedInJobsSource
from signal_agent.sources.jsearch import JSearchSource


@click.group()
def cli() -> None:
    pass


@cli.command()
def init() -> None:
    """Create tables for local/dev use (sqlite). For Postgres, run migrations/001_init.sql instead."""
    settings = load_settings()
    engine = make_engine(settings.database_url)
    init_db(engine)
    click.echo(f"Initialized tables at {settings.database_url}")


@cli.command()
@click.option("--query", default=None, help="Search query, e.g. 'customer support'")
@click.option("--location", default=None, help="Location filter, e.g. 'United States'")
@click.option(
    "--source",
    "source_names",
    multiple=True,
    type=click.Choice(["apify", "jsearch"]),
    default=("apify",),
    help="Which job source(s) to query. Repeat to use more than one.",
)
def run(query: str | None, location: str | None, source_names: tuple[str, ...]) -> None:
    """Fetch job postings, filter to support-hiring signals, and store new ones."""
    settings = load_settings()
    engine = make_engine(settings.database_url)
    session_factory = make_session_factory(engine)

    sources = []
    for name in source_names:
        if name == "apify":
            if not settings.apify_api_token:
                raise click.ClickException("APIFY_API_TOKEN is not set")
            sources.append(
                ApifyLinkedInJobsSource(
                    api_token=settings.apify_api_token,
                    actor_id=settings.apify_linkedin_jobs_actor_id,
                )
            )
        elif name == "jsearch":
            if not settings.rapidapi_jsearch_key:
                raise click.ClickException("RAPIDAPI_JSEARCH_KEY is not set")
            sources.append(JSearchSource(api_key=settings.rapidapi_jsearch_key))

    inserted = collect(
        session_factory,
        sources,
        query=query or settings.default_query,
        location=location or settings.default_location,
    )
    click.echo(f"Inserted {inserted} new job signal(s)")


if __name__ == "__main__":
    cli()
