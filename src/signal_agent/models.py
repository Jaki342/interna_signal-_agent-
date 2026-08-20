from datetime import date, datetime

from sqlalchemy import JSON, Date, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class JobSignal(Base):
    """A job posting that matched our support-hiring taxonomy (Step 1)."""

    __tablename__ = "job_signals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    company_name: Mapped[str] = mapped_column(String, nullable=False)
    company_li_url: Mapped[str | None] = mapped_column(String, nullable=True)
    job_title: Mapped[str] = mapped_column(String, nullable=False)
    job_location: Mapped[str | None] = mapped_column(String, nullable=True)
    job_posted_at: Mapped[date | None] = mapped_column(Date, nullable=True)
    job_url: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    raw_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    matched_keyword: Mapped[str | None] = mapped_column(String, nullable=True)
    status: Mapped[str] = mapped_column(String, nullable=False, default="new")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Company(Base):
    """A company resolved from a job signal, pending/crawled for site content (Step 2)."""

    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    job_signal_id: Mapped[int | None] = mapped_column(ForeignKey("job_signals.id"), nullable=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    domain: Mapped[str | None] = mapped_column(String, nullable=True)
    crawl_status: Mapped[str] = mapped_column(String, nullable=False, default="pending")


class SitePage(Base):
    """A crawled page of a company's public site, chunked for RAG (Step 2).

    `embedding` is stored generically here for cross-database portability during
    development; the Postgres migration defines it as `vector(1536)` via pgvector.
    """

    __tablename__ = "site_pages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    company_id: Mapped[int | None] = mapped_column(ForeignKey("companies.id"), nullable=True)
    url: Mapped[str] = mapped_column(String, nullable=False)
    cleaned_text: Mapped[str | None] = mapped_column(Text, nullable=True)


class DemoSession(Base):
    """A per-company RAG demo agent configuration (Step 3)."""

    __tablename__ = "demo_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    company_id: Mapped[int | None] = mapped_column(ForeignKey("companies.id"), nullable=True)
    agent_config: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
