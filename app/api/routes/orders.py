"""Read-only access to synthetic orders."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies import order_repository
from app.repositories.order_repository import OrderRepository
from app.schemas.order import Order

router = APIRouter(prefix="/orders", tags=["orders"])


@router.get("/{order_id}", response_model=Order)
def get_order(
    order_id: str,
    repository: Annotated[OrderRepository, Depends(order_repository)],
) -> Order:
    """Return the requested synthetic order, or 404 when it does not exist."""
    order = repository.get(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order
