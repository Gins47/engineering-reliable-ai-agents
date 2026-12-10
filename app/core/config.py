from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    openrouter_api_key: SecretStr
    openrouter_url: str
    llm_model: str = "openai/gpt-6-luna"
    llm_temperature: float = 0.0

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
