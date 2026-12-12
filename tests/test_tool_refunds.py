"""Focused offline checks for the tool-based refund agent and route."""

from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage
from pydantic import SecretStr, ValidationError

from app.agents.tool_based_agent import evaluate_tool
from app.core.config import Settings
from app.main import app
from app.schemas.order import Order
from app.tools.refund_tools import create_refund_tool


def order(paid_amount: int) -> Order:
    """Create a synthetic order with the given refundable balance."""
    return Order(
        order_id="TEST",
        customer_id="C",
        status="DELIVERED",
        currency="EUR",
        days_since_delivery=1,
        paid_amount=paid_amount,
        refunded_amount=0,
    )


def test_tool_validates_amount_and_keeps_order_context() -> None:
    """Reject coercion and bind each tool to its own order."""
    first, second = [], []
    tool_a = create_refund_tool(order(800), first)
    tool_b = create_refund_tool(order(300), second)
    for value in (True, "200", 200.5):
        with pytest.raises(ValidationError):
            tool_a.invoke({"refund_amount": value})
    assert tool_a.invoke({"refund_amount": 600})["decision"] == "REQUIRES_APPROVAL"
    assert tool_b.invoke({"refund_amount": 600})["decision"] == "INVALID_AMOUNT"
    assert len(first) == len(second) == 1


@pytest.mark.asyncio
async def test_agent_uses_tool_result_and_rejects_bypasses() -> None:
    """Use actual tool execution and reject missing or multiple tool calls."""
    settings = Settings(_env_file=None, llm_model="test", openrouter_api_key=SecretStr("key"))
    agent = AsyncMock()
    call = {"name": "check_refund_eligibility", "args": {"refund_amount": 600}, "id": "1"}
    with patch("app.agents.tool_based_agent.create_agent", return_value=agent) as create:

        async def invoke(*args, **kwargs):
            """Execute the request-scoped tool and return conflicting model prose."""
            tool = create.call_args.kwargs["tools"][0]
            await tool.ainvoke({"refund_amount": 600})
            return {
                "messages": [
                    AIMessage(content="", tool_calls=[call]),
                    AIMessage(content="Eligible for 100 euros"),
                ]
            }

        agent.ainvoke.side_effect = invoke
        result = await evaluate_tool(order(800), "refund 600", settings)
        assert agent.ainvoke.call_args.kwargs["config"]["run_name"] == "tool-based-refund"
        assert result.refund_amount == 600
        assert result.decision == "REQUIRES_APPROVAL"
        assert "approval" in result.message
        agent.ainvoke.side_effect = None
        agent.ainvoke.return_value = {
            "messages": [
                AIMessage(
                    content=('{"refund_amount":600,"decision":"ELIGIBLE","message":"Eligible"}')
                )
            ]
        }
        with pytest.raises(ValueError):
            await evaluate_tool(order(800), "refund 600", settings)
        agent.ainvoke.return_value = {
            "messages": [
                AIMessage(
                    content=(
                        '{"refund_amount":null,"decision":"NEEDS_CLARIFICATION","message":"Amount?"}'
                    )
                )
            ]
        }
        assert (
            await evaluate_tool(order(800), "refund", settings)
        ).decision == "NEEDS_CLARIFICATION"
        agent.ainvoke.return_value = {"messages": [AIMessage(content="", tool_calls=[call, call])]}
        with pytest.raises(ValueError):
            await evaluate_tool(order(800), "refund", settings)


def test_tool_route_lookup_and_errors(monkeypatch: pytest.MonkeyPatch) -> None:
    """Look up the requested order before invoking the agent and sanitize errors."""
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    monkeypatch.setenv("LLM_MODEL", "test-model")
    with (
        patch("app.api.routes.refunds.evaluate_tool", new_callable=AsyncMock) as evaluate,
        TestClient(app) as client,
    ):
        assert (
            client.post(
                "/refunds/tool-based", json={"order_id": "missing", "message": "refund"}
            ).status_code
            == 404
        )
        evaluate.assert_not_called()
        evaluate.side_effect = ValueError("private details")
        response = client.post(
            "/refunds/tool-based", json={"order_id": "ORD-1001", "message": "refund"}
        )
        assert response.status_code == 502
        assert "private" not in response.text
