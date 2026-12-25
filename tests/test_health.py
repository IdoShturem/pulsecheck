from sqlalchemy import create_engine

from app.config import DATABASE_URL


def test_health(client):
    """Health check reports a working database."""
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_health_database_unavailable(client, monkeypatch):
    """Health check reports an unavailable database."""
    broken_engine = create_engine(DATABASE_URL.set(port=1))
    monkeypatch.setattr("app.main.engine", broken_engine)

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {"status": "error", "database": "unavailable"}
