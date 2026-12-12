"""Keep the offline test suite from exporting traces."""

import pytest


@pytest.fixture(autouse=True)
def disable_external_tracing(monkeypatch: pytest.MonkeyPatch) -> None:
    """Disable Langfuse unless a test explicitly overrides the setting."""
    monkeypatch.setenv("LANGFUSE_ENABLED", "false")
