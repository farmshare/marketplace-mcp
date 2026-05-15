"""
Payment webhook handlers.

Handles callbacks from Stripe and crypto payment providers.
"""

from typing import Optional
from fastapi import APIRouter, Request, HTTPException, Header
from pydantic import BaseModel

from marketplace_mcp.payments import PaymentStatus
from marketplace_mcp.inventory import stock_manager

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


class StripeWebhook(BaseModel):
    """Stripe webhook payload."""
    type: str
    data: dict


@router.post("/stripe")
async def stripe_webhook(
    payload: StripeWebhook,
    signature: Optional[str] = Header(None, alias="stripe-signature"),
):
    """Handle Stripe webhook events."""
    # TODO: Verify signature with webhook secret
    
    if payload.type == "payment_intent.succeeded":
        order_id = payload.data.get("metadata", {}).get("order_id")
        payment_intent_id = payload.data.get("id")
        
        # Confirm stock reservations
        # TODO: Get product_ids from order
        
        return {"status": "processed"}
    
    elif payload.type == "payment_intent.payment_failed":
        # Release stock reservations
        order_id = payload.data.get("metadata", {}).get("order_id")
        # TODO: Release reservations
        return {"status": "processed"}
    
    return {"status": "ignored"}


@router.post("/crypto")
async def crypto_webhook(request: Request):
    """Handle crypto payment callbacks."""
    # TODO: Implement based on provider
    return {"status": "todo"}