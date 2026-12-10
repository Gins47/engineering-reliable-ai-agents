"""Validated, read-only synthetic order data."""

from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Order(BaseModel):
    """An order with whole-euro amounts and a fixed delivery age."""

    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)

    order_id: Annotated[str, Field(min_length=1, pattern=r"\S")]
    customer_id: Annotated[str, Field(min_length=1, pattern=r"\S")]
    status: Literal["DELIVERED"]
    currency: Literal["EUR"]
    days_since_delivery: Annotated[int, Field(ge=0)]
    paid_amount: Annotated[int, Field(ge=0)]
    refunded_amount: Annotated[int, Field(ge=0)]

    @model_validator(mode="after")
    def validate_refunded_amount(self) -> Self:
        """Reject refunds greater than the original payment."""
        if self.refunded_amount > self.paid_amount:
            raise ValueError("Refunded amount exceeds paid amount")
        return self

    @property
    def remaining_amount(self) -> int:
        """Calculate the remaining refundable amount in whole euros."""
        return self.paid_amount - self.refunded_amount
