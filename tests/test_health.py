"""Offline checks for the application bootstrap."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


def test_health_and_swagger_ui(monkeypatch: pytest.MonkeyPatch) -> None:
    """Check that liveness and API documentation are available locally."""
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    monkeypatch.setenv("LLM_MODEL", "test-model")
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}
        assert client.get("/docs").status_code == 200
