import pytest
from fastapi.testclient import TestClient

from app.auth import sessions
from app.database import get_session_factory, reset_database
from app.db_init import init_database


@pytest.fixture()
def client(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_path}")
    reset_database()
    init_database()

    from app.main import app

    with TestClient(app) as test_client:
        yield test_client

    sessions.clear()


@pytest.fixture()
def db_session(client):
    session = get_session_factory()()
    try:
        yield session
    finally:
        session.close()
