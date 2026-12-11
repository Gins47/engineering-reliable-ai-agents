"""Dependencies shared by API routes."""

from fastapi import Request

from app.core.config import Settings
from app.repositories.order_repository import OrderRepository


def order_repository(request: Request) -> OrderRepository:
    """Return the repository initialized for this application."""
    return request.app.state.order_repository


def model_settings(request: Request) -> Settings:
    """Return the model settings validated at application startup."""
    return request.app.state.settings
