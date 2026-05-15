"""
Order tools - Order management.

MCP tools:
- create_order: Place order from cart
- get_order: Get order details
- list_orders: List user's orders
- cancel_order: Cancel pending order
- initiate_payment: Start payment process
"""

from typing import Optional, List
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from enum import Enum
from datetime import datetime

from marketplace_mcp.client import get_client
from marketplace_mcp.auth import AuthUser, require_auth
from marketplace_mcp.payments import (
    PaymentMethod, PaymentStatus, PaymentIntent,
    get_payment_processor,
)
from marketplace_mcp.inventory import stock_manager

router = APIRouter(prefix="/tools", tags=["orders"])


class OrderStatus(str, Enum):
    CREATED = "created"
    PAID = "paid"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CONFIRMED = "confirmed"
    RETURNED = "returned"
    REFUNDED = "refunded"
    CANCELLED = "cancelled"


class OrderItem(BaseModel):
    """Item in an order."""
    product_id: str
    product_name: str
    quantity: int
    price: float
    total: float


class Order(BaseModel):
    """Order model."""
    id: str
    cart_id: Optional[str] = None
    user_id: str
    shop_id: str
    items: List[OrderItem] = []
    subtotal: float = 0.0
    shipping_fee: float = 0.0
    total: float = 0.0
    currency: str = "RUB"
    status: OrderStatus = OrderStatus.CREATED
    created_at: Optional[datetime] = None


@router.post("/orders", response_model=Order)
async def create_order(
    cart_id: str,
    user: AuthUser = Depends(require_auth),
):
    """Create order from cart."""
    client = await get_client()
    
    # Get cart from cart storage (imported from cart module)
    from marketplace_mcp.tools.cart import _carts
    
    if cart_id not in _carts:
        raise HTTPException(status_code=404, detail="Cart not found")
    
    cart_data = _carts[cart_id]
    
    # Validate stock availability
    for item in cart_data["items"]:
        product_id = item["product_id"]
        quantity = item["quantity"]
        
        # Reserve stock
        reserved = await stock_manager.reserve_stock(
            product_id=product_id,
            quantity=quantity,
            order_id="temp",
        )
        
        if not reserved:
            raise HTTPException(
                status_code=400, 
                detail=f"Insufficient stock for product {product_id}"
            )
    
    # Create order via API
    order_data = {
        "user_id": user.user_id,
        "cart_id": cart_id,
        "items": cart_data["items"],
    }
    
    try:
        data = await client.create_order(order_data)
        
        # Update reservations with real order ID
        for res_id, reservation in list(stock_manager._reservations.items()):
            if reservation.status == "active":
                reservation.order_id = str(data["id"])
        
        return Order(
            id=str(data["id"]),
            cart_id=str(data.get("cart_id")),
            user_id=str(data.get("user_id", "")),
            shop_id=str(data.get("shop_id", "")),
            items=[
                OrderItem(
                    product_id=str(i["product_id"]),
                    product_name=i.get("name", ""),
                    quantity=i.get("quantity", 1),
                    price=i.get("price", 0),
                    total=i.get("total", 0),
                )
                for i in data.get("items", [])
            ],
            subtotal=data.get("subtotal", 0),
            total=data.get("total", 0),
            currency=data.get("currency", "RUB"),
            status=OrderStatus(data.get("status", "created")),
            created_at=data.get("created_at"),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create order: {e}")


@router.get("/orders/{order_id}", response_model=Order)
async def get_order(
    order_id: str,
    user: AuthUser = Depends(require_auth),
):
    """Get order details."""
    client = await get_client()
    
    try:
        data = await client.get_order(order_id)
        return Order(
            id=str(data["id"]),
            user_id=str(data.get("user_id", "")),
            shop_id=str(data.get("shop_id", "")),
            items=[
                OrderItem(
                    product_id=str(i["product_id"]),
                    product_name=i.get("name", ""),
                    quantity=i.get("quantity", 1),
                    price=i.get("price", 0),
                    total=i.get("total", 0),
                )
                for i in data.get("items", [])
            ],
            subtotal=data.get("subtotal", 0),
            total=data.get("total", 0),
            currency=data.get("currency", "RUB"),
            status=OrderStatus(data.get("status", "created")),
            created_at=data.get("created_at"),
        )
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Order not found: {e}")


@router.get("/orders", response_model=List[Order])
async def list_orders(
    status: Optional[OrderStatus] = None,
    limit: int = 20,
    user: AuthUser = Depends(require_auth),
):
    """List user's orders."""
    client = await get_client()
    
    try:
        filters = {"limit": limit}
        if status:
            filters["status"] = status.value
        
        data = await client.list_orders(**filters)
        return [
            Order(
                id=str(o["id"]),
                user_id=str(o.get("user_id", "")),
                shop_id=str(o.get("shop_id", "")),
                items=[],
                total=o.get("total", 0),
                currency=o.get("currency", "RUB"),
                status=OrderStatus(o.get("status", "created")),
                created_at=o.get("created_at"),
            )
            for o in data.get("items", [])
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list orders: {e}")


@router.post("/orders/{order_id}/cancel")
async def cancel_order(
    order_id: str,
    user: AuthUser = Depends(require_auth),
):
    """Cancel pending order."""
    raise HTTPException(status_code=501, detail="Not implemented yet")


@router.post("/orders/{order_id}/pay", response_model=PaymentIntent)
async def initiate_payment(
    order_id: str,
    payment_method: PaymentMethod,
    user: AuthUser = Depends(require_auth),
):
    """Initiate payment for order."""
    client = await get_client()
    
    # Get order details
    try:
        data = await client.get_order(order_id)
        amount = data.get("total", 0)
        currency = data.get("currency", "RUB")
    except Exception as e:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # Create payment intent
    processor = get_payment_processor(payment_method)
    intent = await processor.create_payment_intent(
        amount=amount,
        currency=currency,
        order_id=order_id,
    )
    
    return intent