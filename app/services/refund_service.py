"""Deterministic refund eligibility rules."""

from app.schemas.order import Order
from app.schemas.refund import RefundDecision


def evaluate_refund(order: Order, refund_amount: int) -> RefundDecision:
    """Evaluate a whole-euro refund against the order and refund policy."""
    if type(refund_amount) is not int:
        raise TypeError("Refund amount must be an integer number of euros")
    if refund_amount <= 0 or refund_amount > order.remaining_amount:
        return RefundDecision.INVALID_AMOUNT
    if order.days_since_delivery > 30:
        return RefundDecision.REQUIRES_REVIEW
    if refund_amount > 500:
        return RefundDecision.REQUIRES_APPROVAL
    return RefundDecision.ELIGIBLE
