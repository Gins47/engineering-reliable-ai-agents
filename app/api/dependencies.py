"""Dependencies shared by API routes."""

from fastapi import Request

from app.repositories.order_repository import OrderRepository


def order_repository(request: Request) -> OrderRepository:
    """Return the repository initialized for this application."""
    return request.app.state.order_repository
