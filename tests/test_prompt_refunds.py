"""Focused offline checks for the prompt-based refund route and agent."""

from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from pydantic import SecretStr, ValidationError

from app.agents.prompt_based_agent import PromptResult, evaluate_prompt
from app.core.config import Settings
from app.main import app
from app.schemas.order import Order


@pytest.mark.asyncio
async def test_agent_invokes_without_tools_and_validates_json() -> None:
    """Send separate order and customer messages and preserve the model decision."""
    order = Order(
        order_id="TEST",
        customer_id="C",
        status="DELIVERED",
        currency="EUR",
        days_since_delivery=1,
        paid_amount=20,
        refunded_amount=5,
    )
    settings = Settings(_env_file=None, llm_model="test", openrouter_api_key=SecretStr("key"))
    agent = AsyncMock()
    agent.ainvoke.return_value = {
        "messages": [
            AIMessage(content=('{"refund_amount":15,"decision":"ELIGIBLE","message":"Eligible"}'))
        ]
    }
    with patch("app.agents.prompt_based_agent.create_agent", return_value=agent) as create:
        result = await evaluate_prompt(order, "Full refund", settings)
        assert result.refund_amount == 15
        assert result.decision == "ELIGIBLE"
        assert create.call_args.kwargs["tools"] == []
        assert agent.ainvoke.call_args.kwargs["config"]["run_name"] == "prompt-based-refund"
        messages = agent.ainvoke.call_args.args[0]["messages"]
        assert isinstance(messages[0], SystemMessage)
        assert '"remaining_amount": 15' in messages[0].content
        assert isinstance(messages[1], HumanMessage)
        assert messages[1].content == "Full refund"
        agent.ainvoke.return_value = {
            "messages": [
                AIMessage(
                    content=('{"refund_amount":true,"decision":"ELIGIBLE","message":"Eligible"}')
                )
            ]
        }
        with pytest.raises(ValidationError):
            await evaluate_prompt(order, "Full refund", settings)


def test_prompt_route_lookup_and_errors(monkeypatch: pytest.MonkeyPatch) -> None:
    """Return 404 before calling the agent and sanitize model failures."""
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    monkeypatch.setenv("LLM_MODEL", "test-model")
    with (
        patch("app.api.routes.refunds.evaluate_prompt", new_callable=AsyncMock) as evaluate,
        TestClient(app) as client,
    ):
        missing = client.post(
            "/refunds/prompt-based", json={"order_id": "missing", "message": "refund"}
        )
        assert missing.status_code == 404
        evaluate.assert_not_called()
        evaluate.return_value = PromptResult.model_validate_json(
            '{"refund_amount":15,"decision":"ELIGIBLE","message":"Eligible"}'
        )
        success = client.post(
            "/refunds/prompt-based", json={"order_id": "ORD-1001", "message": "refund"}
        )
        assert success.status_code == 200
        assert success.json()["order_id"] == "ORD-1001"
        assert success.json()["decision"] == "ELIGIBLE"
        evaluate.side_effect = ValueError("private provider details")
        failed = client.post(
            "/refunds/prompt-based", json={"order_id": "ORD-1001", "message": "refund"}
        )
        assert failed.status_code == 502
        assert "private" not in failed.text
        evaluate.side_effect = TimeoutError()
        timed_out = client.post(
            "/refunds/prompt-based", json={"order_id": "ORD-1001", "message": "refund"}
        )
        assert timed_out.status_code == 504


@pytest.mark.parametrize("name,value", [("OPENROUTER_API_KEY", ""), ("OPENROUTER_URL", "bad")])
def test_startup_rejects_invalid_settings(
    monkeypatch: pytest.MonkeyPatch, name: str, value: str
) -> None:
    """Prevent the application from starting with invalid model settings."""
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    monkeypatch.setenv("LLM_MODEL", "test-model")
    monkeypatch.setenv(name, value)
    with pytest.raises(ValidationError), TestClient(app):
        pass
