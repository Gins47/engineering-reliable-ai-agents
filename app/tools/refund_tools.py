"""Request-scoped tool for evaluating refund eligibility."""

from typing import Annotated

from langchain_core.tools import BaseTool, tool
from pydantic import BaseModel, ConfigDict, Field

from app.schemas.order import Order
from app.schemas.refund import RefundDecision
from app.services.refund_service import evaluate_refund


class RefundToolInput(BaseModel):
    """Require a whole-euro amount without coercion."""

    model_config = ConfigDict(extra="forbid", strict=True)
    refund_amount: Annotated[int, Field(strict=True)]


def create_refund_tool(order: Order, results: list[tuple[int, RefundDecision]]) -> BaseTool:
    """Bind the order and successful evaluations to this request."""

    @tool(args_schema=RefundToolInput)
    def check_refund_eligibility(refund_amount: int) -> dict:
        """Evaluate the requested whole-euro refund amount for the current order."""
        decision = evaluate_refund(order, refund_amount)
        results.append((refund_amount, decision))
        return {"refund_amount": refund_amount, "decision": decision.value}

    return check_refund_eligibility
