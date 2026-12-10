"""Offline checks for the application bootstrap."""

from fastapi.testclient import TestClient

from app.main import app


def test_health_and_swagger_ui() -> None:
    """Check that liveness and API documentation are available locally."""
    client = TestClient(app)

    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert client.get("/docs").status_code == 200
