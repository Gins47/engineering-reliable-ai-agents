"""Construct the shared OpenRouter model on demand."""

from langchain_openai import ChatOpenAI

from app.core.config import Settings


def create_llm(settings: Settings | None = None) -> ChatOpenAI:
    """Create a configured model without making a provider request."""
    settings = settings or Settings()
    if not settings.openrouter_api_key.get_secret_value().strip():
        raise ValueError("OPENROUTER_API_KEY is required to use the model")

    provider = None
    if settings.llm_provider.strip():
        provider = {
            "order": [settings.llm_provider.strip()],
            "allow_fallbacks": False,
            "require_parameters": True,
        }

    return ChatOpenAI(
        model=settings.llm_model,
        api_key=settings.openrouter_api_key,
        base_url=settings.openrouter_url,
        temperature=settings.llm_temperature,
        timeout=settings.llm_timeout_seconds,
        max_retries=settings.llm_max_retries,
        extra_body={"provider": provider} if provider else None,
    )
