"""Focused checks of the shared refund API types."""

import pytest
from pydantic import ValidationError

from app.schemas.refund import RefundDecision, RefundRequest, RefundResponse


@pytest.mark.parametrize(
    "body",
    [
        {"order_id": " ", "message": "refund"},
        {"order_id": "ORD-1001", "message": " "},
        {"order_id": "ORD-1001", "message": "x" * 1001},
        {"order_id": "ORD-1001", "message": "refund", "customer_id": "CUS-002"},
    ],
)
def test_invalid_request(body: dict) -> None:
    """Reject blank fields, oversized messages and unexpected fields."""
    with pytest.raises(ValidationError):
        RefundRequest.model_validate(body)


def test_response_requires_strict_whole_euro_amount() -> None:
    """Prevent coercion of model-provided response amounts."""
    for amount in (True, "100", 100.0):
        with pytest.raises(ValidationError):
            RefundResponse(
                order_id="ORD-1001",
                refund_amount=amount,
                decision=RefundDecision.ELIGIBLE,
                message="Eligible",
            )
