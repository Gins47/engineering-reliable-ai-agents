"""Configuration shared by the refund agents."""

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Load model settings without requiring credentials at application startup."""

    openrouter_api_key: SecretStr = SecretStr("")
    openrouter_url: str = "https://openrouter.ai/api/v1"
    llm_model: str
    llm_temperature: float = 0.0
    llm_provider: str = ""
    llm_timeout_seconds: int = Field(default=30, gt=0)
    llm_max_retries: int = Field(default=0, ge=0)
    agent_recursion_limit: int = Field(default=12, gt=0)

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
