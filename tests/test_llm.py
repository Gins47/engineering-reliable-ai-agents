"""Offline checks for shared model configuration."""

from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr, ValidationError

from app.core.config import Settings
from app.core.llm import create_llm
from app.core.tracing import agent_config
from app.main import app


def test_model_configuration() -> None:
    """Pass shared settings and provider restrictions to the model."""
    settings = Settings(
        _env_file=None,
        openrouter_api_key=SecretStr("test-key"),
        llm_model="test-model",
        llm_max_retries=0,
        llm_provider="test-provider",
        llm_timeout_seconds=15,
    )
    model = create_llm(settings)
    assert model.model_name == settings.llm_model
    assert model.request_timeout == 15
    assert model.max_retries == 0
    assert model.openai_api_base == settings.openrouter_url
    assert model.openai_api_key == settings.openrouter_api_key
    assert model.extra_body == {
        "provider": {
            "order": ["test-provider"],
            "allow_fallbacks": False,
            "require_parameters": True,
        }
    }


def test_missing_api_key() -> None:
    """Reject missing credentials when settings are loaded."""
    with pytest.raises(ValidationError, match="OPENROUTER_API_KEY"):
        Settings(_env_file=None, openrouter_api_key=SecretStr(""), llm_model="test-model")


def test_optional_tracing() -> None:
    """Keep tracing off by default and configure the callback when enabled."""
    settings = Settings(
        _env_file=None,
        openrouter_api_key=SecretStr("key"),
        llm_model="test",
        langfuse_enabled=False,
    )
    assert "callbacks" not in agent_config(settings, "test")
    settings = Settings(
        _env_file=None,
        openrouter_api_key=SecretStr("key"),
        llm_model="test",
        langfuse_enabled=True,
        langfuse_public_key="public",
        langfuse_secret_key=SecretStr("secret"),
    )
    with patch("app.core.tracing.CallbackHandler") as callback:
        config = agent_config(settings, "test")
    callback.assert_called_once_with(public_key="public")
    assert config["callbacks"] == [callback.return_value]


def test_tracing_requires_credentials() -> None:
    """Reject enabled tracing when Langfuse credentials are missing."""
    with pytest.raises(ValidationError, match="Langfuse public and secret keys"):
        Settings(
            _env_file=None,
            openrouter_api_key=SecretStr("key"),
            llm_model="test",
            langfuse_enabled=True,
            langfuse_public_key="",
            langfuse_secret_key=SecretStr(""),
        )


def test_tracing_client_lifecycle(monkeypatch: pytest.MonkeyPatch) -> None:
    """Initialize tracing at startup and flush it on shutdown."""
    monkeypatch.setenv("OPENROUTER_API_KEY", "key")
    monkeypatch.setenv("LLM_MODEL", "test")
    monkeypatch.setenv("LANGFUSE_ENABLED", "true")
    monkeypatch.setenv("LANGFUSE_PUBLIC_KEY", "public")
    monkeypatch.setenv("LANGFUSE_SECRET_KEY", "secret")
    with patch("app.main.Langfuse") as client:
        with TestClient(app):
            client.assert_called_once()
        client.return_value.shutdown.assert_called_once()
