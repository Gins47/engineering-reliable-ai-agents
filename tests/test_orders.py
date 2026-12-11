"""Offline checks for order data."""

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.main import app as main_app
from app.repositories.order_repository import OrderRepository


def test_fixture_and_immutable_remaining_balance() -> None:
    """Load the real fixture and calculate the partially refunded balance."""
    repository = OrderRepository()
    order = repository.get("ORD-1004")
    assert order is not None
    assert (order.paid_amount, order.refunded_amount, order.remaining_amount) == (950, 100, 850)
    with pytest.raises(ValidationError):
        order.paid_amount = 1


@pytest.mark.parametrize(
    "change",
    [
        {"paid_amount": True},
        {"paid_amount": "800"},
        {"refunded_amount": 801},
        {"days_since_delivery": -1},
        {"currency": "USD"},
        {"status": "PENDING"},
        {"extra": 1},
    ],
)
def test_rejects_invalid_fixture_records(tmp_path: Path, change: dict) -> None:
    """Reject malformed fixture values during repository initialization."""
    order = OrderRepository().get("ORD-1001")
    assert order is not None
    data = order.model_dump() | change
    path = tmp_path / "orders.json"
    path.write_text(json.dumps([data]), encoding="utf-8")
    with pytest.raises(ValidationError):
        OrderRepository(path)


def test_rejects_duplicate_orders(tmp_path: Path) -> None:
    """Reject duplicate IDs instead of silently replacing an order."""
    order = OrderRepository().get("ORD-1001")
    assert order is not None
    path = tmp_path / "orders.json"
    path.write_text(json.dumps([order.model_dump(), order.model_dump()]), encoding="utf-8")
    with pytest.raises(ValueError, match="Duplicate order ID"):
        OrderRepository(path)


def test_application_initializes_repository(monkeypatch: pytest.MonkeyPatch) -> None:
    """Initialize order data when the application starts."""
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    monkeypatch.setenv("LLM_MODEL", "test-model")
    with TestClient(main_app) as client:
        assert client.get("/health").status_code == 200
        assert main_app.state.order_repository.get("ORD-1004").remaining_amount == 850
