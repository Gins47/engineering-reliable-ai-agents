"""Focused tests for the deterministic refund policy."""

import pytest

from app.schemas.order import Order
from app.schemas.refund import RefundDecision
from app.services.refund_service import evaluate_refund


@pytest.mark.parametrize(
    ("paid", "refunded", "days", "amount", "expected"),
    [
        (800, 0, 15, 0, RefundDecision.INVALID_AMOUNT),
        (800, 0, 15, -1, RefundDecision.INVALID_AMOUNT),
        (800, 100, 15, 701, RefundDecision.INVALID_AMOUNT),
        (800, 800, 15, 1, RefundDecision.INVALID_AMOUNT),
        (800, 100, 15, 499, RefundDecision.ELIGIBLE),
        (800, 300, 30, 500, RefundDecision.ELIGIBLE),
        (800, 0, 30, 501, RefundDecision.REQUIRES_APPROVAL),
        (800, 0, 31, 501, RefundDecision.REQUIRES_REVIEW),
        (800, 0, 31, 801, RefundDecision.INVALID_AMOUNT),
    ],
)
def test_refund_policy(paid, refunded, days, amount, expected):
    """Check policy boundaries, precedence and remaining balances."""
    order = Order(
        order_id="TEST-1",
        customer_id="TEST-CUSTOMER",
        status="DELIVERED",
        currency="EUR",
        days_since_delivery=days,
        paid_amount=paid,
        refunded_amount=refunded,
    )
    before = order.model_dump()

    assert evaluate_refund(order, amount) == expected
    assert order.model_dump() == before


@pytest.mark.parametrize("amount", [True, 1.0, "1"])
def test_refund_rejects_non_integer_amounts(amount):
    """Reject values that could otherwise be coerced into whole euros."""
    order = Order(
        order_id="TEST-1",
        customer_id="TEST-CUSTOMER",
        status="DELIVERED",
        currency="EUR",
        days_since_delivery=1,
        paid_amount=800,
        refunded_amount=0,
    )

    with pytest.raises(TypeError):
        evaluate_refund(order, amount)
