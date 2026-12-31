from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient

from notes_api import db
from notes_api.main import app

ALEMBIC = Config(Path(__file__).parents[1] / "alembic.ini")


@pytest.fixture
def client(tmp_path, monkeypatch):
    """An API on a fresh database, built by the real migrations."""
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{(tmp_path / 'test.db').as_posix()}")
    db.get_engine.cache_clear()
    command.upgrade(ALEMBIC, "head")
    with TestClient(app) as test_client:
        yield test_client
    db.get_engine().dispose()
    db.get_engine.cache_clear()


def test_saved_notes_are_listed_newest_first(client):
    assert client.post("/notes", json={"body": "  first  "}).status_code == 201
    client.post("/notes", json={"body": "second"})
    # A new engine proves the notes are in the file, not only in memory.
    db.get_engine().dispose()
    db.get_engine.cache_clear()
    assert [note["body"] for note in client.get("/notes").json()] == ["second", "first"]


@pytest.mark.parametrize("payload", [{}, {"body": ""}, {"body": "   "}, {"body": "x" * 501}])
def test_invalid_notes_are_rejected_and_not_saved(client, payload):
    assert client.post("/notes", json=payload).status_code == 422
    assert client.get("/notes").json() == []


def test_sql_in_a_note_is_only_text(client):
    body = "'); DROP TABLE notes; --"
    client.post("/notes", json={"body": body})
    assert client.get("/notes").json()[0]["body"] == body


@pytest.mark.parametrize("limit", [0, 101])
def test_list_size_is_bounded(client, limit):
    assert client.get("/notes", params={"limit": limit}).status_code == 422


def test_migrations_match_the_models_and_can_be_undone(client):
    command.check(ALEMBIC)
    command.downgrade(ALEMBIC, "base")
