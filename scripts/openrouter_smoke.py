"""Optional live OpenRouter check; running this script may incur charges."""

import asyncio

from app.core.config import Settings
from app.core.llm import create_llm


async def main() -> None:
    """Send one small request and report whether the provider responds."""
    try:
        settings = Settings()
        key_present = bool(settings.openrouter_api_key.get_secret_value().strip())
        print(f"API key loaded: {'yes' if key_present else 'no'}", flush=True)
        model = create_llm(settings)
        key_passed = model.openai_api_key == settings.openrouter_api_key
        print(f"API key passed to model: {'yes' if key_passed else 'no'}")
        print(f"Model: {model.model_name}")
        print(f"Base URL: {model.openai_api_base}")
        print(f"Temperature: {model.temperature}")
        print(f"Provider routing: {settings.llm_provider or 'automatic'}")
        print(f"Retries: {model.max_retries}")
        print(f"Model timeout: {model.request_timeout}s")
        print(f"Waiting for OpenRouter (timeout: {settings.llm_timeout_seconds}s)...", flush=True)
        response = await asyncio.wait_for(
            model.ainvoke("Reply with OK."), timeout=settings.llm_timeout_seconds
        )
    except TimeoutError:
        print("OpenRouter smoke test timed out.")
        raise SystemExit(1) from None
    except Exception:  # noqa: BLE001 - Do not expose provider errors or credentials.
        print("OpenRouter smoke test failed; check configuration and provider availability.")
        raise SystemExit(1) from None
    print(f"OpenRouter response: {response.content}")


if __name__ == "__main__":
    asyncio.run(main())
