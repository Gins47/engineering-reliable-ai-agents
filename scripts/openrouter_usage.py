"""Show usage and spending limits for the configured OpenRouter API key."""

import json
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class UsageSettings(BaseSettings):
    openrouter_api_key: SecretStr | None = None

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


def main() -> int:
    key = UsageSettings().openrouter_api_key
    if key is None or not key.get_secret_value().strip():
        print("Set OPENROUTER_API_KEY in .env or the environment.", file=sys.stderr)
        return 1

    request = Request(
        "https://openrouter.ai/api/v1/key",
        headers={"Authorization": f"Bearer {key.get_secret_value()}"},
    )
    try:
        with urlopen(request, timeout=10) as response:
            data = json.load(response)["data"]
    except HTTPError as exc:
        print(f"OpenRouter request failed (HTTP {exc.code}).", file=sys.stderr)
        return 1
    except (URLError, TimeoutError, ValueError, KeyError):
        print("Could not retrieve OpenRouter usage.", file=sys.stderr)
        return 1

    for label, field in (
        ("Total usage (USD)", "usage"),
        ("Daily usage (USD)", "usage_daily"),
        ("Monthly usage (USD)", "usage_monthly"),
        ("Key limit (USD)", "limit"),
        ("Limit remaining (USD)", "limit_remaining"),
        ("Limit reset", "limit_reset"),
    ):
        value = data.get(field)
        print(f"{label}: {value if value is not None else 'not set'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
