"""Check the order details route with independent synthetic records."""

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.api.dependencies import order_repository
from app.main import app
from app.repositories.order_repository import OrderRepository


def test_order_details(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Return orders for either customer and 404 for a missing ID."""
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    monkeypatch.setenv("LLM_MODEL", "test-model")
    orders = [
        {
            "order_id": "OWN",
            "customer_id": "CUS-001",
            "status": "DELIVERED",
            "currency": "EUR",
            "days_since_delivery": 1,
            "paid_amount": 25,
            "refunded_amount": 5,
        },
        {
            "order_id": "OTHER",
            "customer_id": "CUS-002",
            "status": "DELIVERED",
            "currency": "EUR",
            "days_since_delivery": 1,
            "paid_amount": 25,
            "refunded_amount": 0,
        },
    ]
    path = tmp_path / "orders.json"
    path.write_text(json.dumps(orders), encoding="utf-8")
    repository = OrderRepository(path)
    app.dependency_overrides[order_repository] = lambda: repository
    try:
        with TestClient(app) as client:
            response = client.get("/orders/OWN")
            assert response.status_code == 200
            assert response.json() == orders[0]
            missing = client.get("/orders/MISSING")
            other = client.get("/orders/OTHER")
            assert other.status_code == 200
            assert other.json() == orders[1]
            assert missing.status_code == 404
    finally:
        app.dependency_overrides.pop(order_repository)
