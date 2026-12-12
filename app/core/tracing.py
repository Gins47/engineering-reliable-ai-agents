"""Optional Langfuse callbacks for agent invocations."""

from langchain_core.runnables import RunnableConfig
from langfuse.langchain import CallbackHandler

from app.core.config import Settings


def agent_config(settings: Settings, name: str) -> RunnableConfig:
    """Build the shared agent configuration and enable tracing when requested."""
    config: RunnableConfig = {"recursion_limit": settings.agent_recursion_limit, "run_name": name}
    if settings.langfuse_enabled:
        config["callbacks"] = [CallbackHandler(public_key=settings.langfuse_public_key)]
    return config
