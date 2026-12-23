from fastapi.testclient import TestClient

from app.main import app


def test_health():
    """Health check reports a working database."""
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}
