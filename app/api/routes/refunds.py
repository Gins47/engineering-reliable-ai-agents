"""Refund eligibility routes for the educational demo."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from openai import APITimeoutError

from app.agents.prompt_based_agent import evaluate_prompt
from app.agents.tool_based_agent import evaluate_tool
from app.api.dependencies import model_settings, order_repository
from app.core.config import Settings
from app.repositories.order_repository import OrderRepository
from app.schemas.refund import RefundRequest, RefundResponse

router = APIRouter(prefix="/refunds", tags=["refunds"])


@router.post(
    "/prompt-based",
    response_model=RefundResponse,
    description="Experimental model-generated eligibility opinion; no refund is processed.",
)
async def prompt_based_refund(
    request: RefundRequest,
    repository: Annotated[OrderRepository, Depends(order_repository)],
    settings: Annotated[Settings, Depends(model_settings)],
) -> RefundResponse:
    """Look up an order and return the model's validated baseline opinion."""
    order = repository.get(request.order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    try:
        result = await evaluate_prompt(order, request.message, settings)
    except (TimeoutError, APITimeoutError):
        raise HTTPException(status_code=504, detail="Model request timed out") from None
    except Exception:  # noqa: BLE001 - Do not expose provider errors or model output.
        raise HTTPException(status_code=502, detail="Model request failed") from None
    return RefundResponse(order_id=order.order_id, **result.model_dump())


@router.post(
    "/tool-based",
    response_model=RefundResponse,
    description="Eligibility decision evaluated by application code; no refund is processed.",
)
async def tool_based_refund(
    request: RefundRequest,
    repository: Annotated[OrderRepository, Depends(order_repository)],
    settings: Annotated[Settings, Depends(model_settings)],
) -> RefundResponse:
    """Look up an order and return the tool-based eligibility result."""
    order = repository.get(request.order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    try:
        result = await evaluate_tool(order, request.message, settings)
    except (TimeoutError, APITimeoutError):
        raise HTTPException(status_code=504, detail="Model request timed out") from None
    except Exception:  # noqa: BLE001 - Do not expose provider errors or model output.
        raise HTTPException(status_code=502, detail="Model request failed") from None
    return RefundResponse(order_id=order.order_id, **result.model_dump())
