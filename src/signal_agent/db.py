from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from signal_agent.models import Base


def make_engine(database_url: str) -> Engine:
    return create_engine(database_url)


def make_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine)


def init_db(engine: Engine) -> None:
    """Create tables for local/dev use (sqlite). In Postgres, prefer migrations/001_init.sql."""
    Base.metadata.create_all(engine)
