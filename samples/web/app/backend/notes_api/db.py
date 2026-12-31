"""Database access. DATABASE_URL chooses the database; the default is a local SQLite file."""

import os
from collections.abc import Iterator
from functools import lru_cache

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session


class Base(DeclarativeBase):
    pass


def database_url() -> str:
    return os.environ.get("DATABASE_URL", "sqlite:///notes.db")


@lru_cache
def get_engine() -> Engine:
    engine = create_engine(database_url())
    if engine.dialect.name == "sqlite":

        @event.listens_for(engine, "connect")
        def configure_sqlite(connection, _record) -> None:
            # Readers no longer block the writer, and a busy database waits instead of failing.
            connection.execute("PRAGMA journal_mode=WAL")
            connection.execute("PRAGMA busy_timeout=5000")
            connection.execute("PRAGMA foreign_keys=ON")

    return engine


def get_session() -> Iterator[Session]:
    with Session(get_engine()) as session:
        yield session
