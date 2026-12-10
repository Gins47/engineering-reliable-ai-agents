"""Offline checks for shared model configuration."""

import pytest
from pydantic import SecretStr

from app.core.config import Settings
from app.core.llm import create_llm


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
    """Report missing credentials only when a model is requested."""
    settings = Settings(_env_file=None, openrouter_api_key=SecretStr(""), llm_model="test-model")
    with pytest.raises(ValueError, match="OPENROUTER_API_KEY"):
        create_llm(settings)
