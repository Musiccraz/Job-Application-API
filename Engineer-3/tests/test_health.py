from app.db.session import get_db


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_readiness_when_database_is_up(client):
    response = client.get("/readiness")
    assert response.status_code == 200
    assert response.json() == {"status": "ready", "database": "up"}


def test_readiness_when_database_is_down(client, json_logs):
    class BrokenSession:
        async def execute(self, *args, **kwargs):
            raise RuntimeError("database is down")

    async def broken_get_db():
        yield BrokenSession()

    client.app.dependency_overrides[get_db] = broken_get_db

    response = client.get("/readiness")
    assert response.status_code == 503
    assert response.json() == {"status": "unavailable", "database": "down"}
    assert any(line.get("event") == "readiness_failed" for line in json_logs())

    # Liveness does not depend on the database.
    assert client.get("/health").status_code == 200
