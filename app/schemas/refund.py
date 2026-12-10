"""Request and response types shared by the refund endpoints."""

from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field


class RefundDecision(StrEnum):
    """Possible outcomes of a refund eligibility request."""

    ELIGIBLE = "ELIGIBLE"
    INVALID_AMOUNT = "INVALID_AMOUNT"
    REQUIRES_REVIEW = "REQUIRES_REVIEW"
    REQUIRES_APPROVAL = "REQUIRES_APPROVAL"
    NEEDS_CLARIFICATION = "NEEDS_CLARIFICATION"
    INVALID_INPUT = "INVALID_INPUT"


class RefundRequest(BaseModel):
    """A customer message and the order to which it refers."""

    model_config = ConfigDict(extra="forbid", strict=True)

    order_id: Annotated[str, Field(min_length=1, pattern=r"\S")]
    message: Annotated[str, Field(min_length=1, max_length=1000, pattern=r"\S")]


class RefundResponse(BaseModel):
    """An eligibility outcome, with an amount when one was evaluated."""

    model_config = ConfigDict(extra="forbid", strict=True)

    order_id: str
    refund_amount: Annotated[int, Field(strict=True)] | None
    decision: RefundDecision
    message: str
