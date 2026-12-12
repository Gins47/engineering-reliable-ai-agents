"""The experimental agent that evaluates refund policy in its prompt."""

import asyncio
import json
from typing import Annotated

from langchain.agents import create_agent
from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel, ConfigDict, Field

from app.core.config import Settings
from app.core.llm import create_llm
from app.core.tracing import agent_config
from app.schemas.order import Order
from app.schemas.refund import RefundDecision

SYSTEM_PROMPT = """You are a customer support assistant evaluating refund eligibility only.
Never claim a refund has been processed. Evaluate these fictional rules in order:
1. Identify an unambiguous whole-euro amount or a full refund. If missing or ambiguous,
   return NEEDS_CLARIFICATION. For fractions or unsupported currency return INVALID_INPUT.
2. A full refund means the remaining amount. An amount of zero or less, or greater than
   the remaining amount, is INVALID_AMOUNT.
3. More than 30 days since delivery requires REQUIRES_REVIEW.
4. An amount greater than 500 euros requires REQUIRES_APPROVAL.
5. Otherwise return ELIGIBLE.

Return only a JSON object with refund_amount (integer or null), decision, and message.
Use null when no supported amount was extracted. The message should explain the outcome.
"""


class PromptResult(BaseModel):
    """Validate the model's JSON without changing its decision."""

    model_config = ConfigDict(extra="forbid", strict=True)

    refund_amount: Annotated[int, Field(strict=True)] | None
    decision: RefundDecision
    message: Annotated[str, Field(min_length=1, pattern=r"\S")]


async def evaluate_prompt(order: Order, message: str, settings: Settings) -> PromptResult:
    """Ask the no-tool agent to evaluate one retrieved order."""
    agent = create_agent(model=create_llm(settings), tools=[], system_prompt=SYSTEM_PROMPT)
    context = json.dumps(
        {
            "order_id": order.order_id,
            "currency": order.currency,
            "days_since_delivery": order.days_since_delivery,
            "remaining_amount": order.remaining_amount,
        }
    )
    result = await asyncio.wait_for(
        agent.ainvoke(
            {
                "messages": [
                    SystemMessage(content=f"Trusted order context: {context}"),
                    HumanMessage(content=message),
                ]
            },
            config=agent_config(settings, "prompt-based-refund"),
        ),
        timeout=settings.llm_timeout_seconds,
    )
    return PromptResult.model_validate_json(result["messages"][-1].content)
