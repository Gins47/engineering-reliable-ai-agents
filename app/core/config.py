"""Configuration shared by the refund agents."""

from pydantic import AnyHttpUrl, Field, SecretStr, TypeAdapter, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Load and validate the model settings shared by the application."""

    openrouter_api_key: SecretStr = SecretStr("")
    openrouter_url: str = "https://openrouter.ai/api/v1"
    llm_model: str = Field(min_length=1, pattern=r"\S")
    llm_temperature: float = 0.0
    llm_provider: str = ""
    llm_timeout_seconds: int = Field(default=30, gt=0)
    llm_max_retries: int = Field(default=0, ge=0)
    agent_recursion_limit: int = Field(default=12, gt=0)

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @field_validator("openrouter_url")
    @classmethod
    def validate_url(cls, value: str) -> str:
        """Require a valid HTTP or HTTPS provider URL."""
        TypeAdapter(AnyHttpUrl).validate_python(value)
        return value

    @field_validator("openrouter_api_key")
    @classmethod
    def validate_api_key(cls, value: SecretStr) -> SecretStr:
        """Require a non-blank key without exposing it in the error message."""
        if not value.get_secret_value().strip():
            raise ValueError("OPENROUTER_API_KEY is required to use the model")
        return value
