import io
import json
import logging
from collections.abc import Callable, Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import NullPool

from app.core.deps import get_session_factory
from app.core.logging import JsonFormatter
from app.core.time import utcnow
from app.db.session import get_db
from app.main import app
from app.models import Application, Base


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    return tmp_path / "test.db"


@pytest.fixture
def sync_engine(db_path: Path) -> Iterator[Engine]:
    engine = create_engine(f"sqlite:///{db_path.as_posix()}")
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def session_factory(
    db_path: Path, sync_engine: Engine
) -> async_sessionmaker[AsyncSession]:
    engine = create_async_engine(
        f"sqlite+aiosqlite:///{db_path.as_posix()}", poolclass=NullPool
    )

    @event.listens_for(engine.sync_engine, "connect")
    def _enable_fks(dbapi_conn, _record):
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    return async_sessionmaker(engine, expire_on_commit=False)


@pytest.fixture
def client(session_factory: async_sessionmaker[AsyncSession]) -> Iterator[TestClient]:
    async def override_get_db():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_session_factory] = lambda: session_factory
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def make_headers(client: TestClient) -> Callable[..., dict[str, str]]:
    def _make(email: str, password: str = "Passw0rd123") -> dict[str, str]:
        client.post("/auth/register", json={"email": email, "password": password})
        response = client.post(
            "/auth/login", data={"username": email, "password": password}
        )
        return {"Authorization": f"Bearer {response.json()['access_token']}"}

    return _make


@pytest.fixture
def auth_headers(make_headers) -> dict[str, str]:
    return make_headers("alice@example.com")


@pytest.fixture
def other_headers(make_headers) -> dict[str, str]:
    return make_headers("bob@example.com")


@pytest.fixture
def company(client: TestClient, auth_headers: dict[str, str]) -> dict:
    response = client.post(
        "/companies", json={"name": "Acme Corp"}, headers=auth_headers
    )
    assert response.status_code == 201, response.text
    return response.json()


@pytest.fixture
def make_application(client: TestClient, auth_headers: dict[str, str], company: dict):
    def _make(**overrides) -> dict:
        payload = {"company_id": company["id"], "role": "Backend Engineer", **overrides}
        response = client.post("/applications", json=payload, headers=auth_headers)
        assert response.status_code == 201, response.text
        return response.json()

    return _make


@pytest.fixture
def backdate(sync_engine: Engine) -> Callable[[int, int], None]:
    """Pretend an application entered its current status `days` days ago."""

    def _backdate(application_id: int, days: int) -> None:
        with Session(sync_engine) as session:
            row = session.get(Application, application_id)
            row.status_changed_at = utcnow() - timedelta(days=days)
            session.commit()

    return _backdate


@pytest.fixture
def json_logs() -> Iterator[Callable[[], list[dict]]]:
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.addHandler(handler)
    yield lambda: [
        json.loads(line) for line in stream.getvalue().splitlines() if line.strip()
    ]
    root.removeHandler(handler)
