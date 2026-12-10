from langchain_openrouter import ChatOpenRouter

from app.core.config import settings


def create_llm() -> ChatOpenRouter:
    """Create a chat model using the configured OpenRouter settings."""
    return ChatOpenRouter(
        model=settings.llm_model,
        api_key=settings.openrouter_api_key.get_secret_value(),
        temperature=settings.llm_temperature,
    )
