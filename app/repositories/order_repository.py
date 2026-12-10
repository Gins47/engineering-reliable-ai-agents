"""Read and validate the synthetic order fixture."""

import json
from pathlib import Path

from pydantic import TypeAdapter

from app.schemas.order import Order

ORDERS_PATH = Path(__file__).resolve().parent.parent / "data" / "orders.json"


class OrderRepository:
    """Load immutable orders once and look them up by ID."""

    def __init__(self, path: Path = ORDERS_PATH) -> None:
        """Validate the complete fixture and reject duplicate order IDs."""
        orders = TypeAdapter(list[Order]).validate_python(
            json.loads(path.read_text(encoding="utf-8"))
        )
        self._orders = {order.order_id: order for order in orders}
        if len(self._orders) != len(orders):
            raise ValueError("Duplicate order ID")

    def get(self, order_id: str) -> Order | None:
        """Return an immutable order, or None when it does not exist."""
        return self._orders.get(order_id)
