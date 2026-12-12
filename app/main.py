"""FastAPI application for the refund eligibility demo."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from langfuse import Langfuse

from app.api.routes.orders import router as orders_router
from app.api.routes.refunds import router as refunds_router
from app.core.config import Settings
from app.repositories.order_repository import OrderRepository


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Initialize validated settings and order data when the application starts."""
    app.state.settings = Settings()
    app.state.order_repository = OrderRepository()
    settings = app.state.settings
    langfuse = None
    if settings.langfuse_enabled:
        langfuse = Langfuse(
            public_key=settings.langfuse_public_key,
            secret_key=settings.langfuse_secret_key.get_secret_value(),
            base_url=settings.langfuse_base_url,
        )
    try:
        yield
    finally:
        if langfuse is not None:
            langfuse.shutdown()


app = FastAPI(title="Engineering Reliable AI Agents", lifespan=lifespan)
app.include_router(orders_router)
app.include_router(refunds_router)


@app.get("/health")
def health() -> dict[str, str]:
    """Report that the local application is running."""
    return {"status": "ok"}
