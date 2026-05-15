"""
Cart tools - Shopping cart management.

MCP tools:
- create_cart: Initialize a new shopping cart
- add_to_cart: Add item to cart
- remove_from_cart: Remove item from cart
- get_cart: View cart contents
- clear_cart: Empty the cart
"""

from typing import Optional, List
from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel, Field

router = APIRouter(prefix="/tools", tags=["cart"])

# In-memory cart storage (replace with Redis/DB in production)
_carts: dict[str, dict] = {}


class CartItem(BaseModel):
    """Item in shopping cart."""
    product_id: str
    quantity: int = Field(default=1, ge=1)
    variation_id: Optional[str] = None
    notes: Optional[str] = None


class Cart(BaseModel):
    """Shopping cart."""
    id: str
    user_id: Optional[str] = None
    items: List[CartItem] = []
    subtotal: float = 0.0
    currency: str = "RUB"


@router.post("/cart", response_model=Cart)
async def create_cart(
    user_id: Optional[str] = Header(None, alias="X-User-ID"),
    x_auth_token: Optional[str] = Header(None, alias="X-Auth-Token"),
):
    """Create a new shopping cart."""
    import uuid
    cart_id = str(uuid.uuid4())
    
    cart = {
        "id": cart_id,
        "user_id": user_id,
        "items": [],
        "subtotal": 0.0,
        "currency": "RUB",
    }
    _carts[cart_id] = cart
    
    return Cart(**cart)


@router.post("/cart/items", response_model=Cart)
async def add_to_cart(
    item: CartItem,
    cart_id: str = Header(..., alias="X-Cart-ID"),
):
    """Add item to cart."""
    if cart_id not in _carts:
        raise HTTPException(status_code=404, detail="Cart not found")
    
    cart_data = _carts[cart_id]
    
    # Check if item already exists
    for existing in cart_data["items"]:
        if existing["product_id"] == item.product_id:
            existing["quantity"] += item.quantity
            break
    else:
        cart_data["items"].append(item.model_dump())
    
    return Cart(**cart_data)


@router.get("/cart/{cart_id}", response_model=Cart)
async def get_cart(cart_id: str):
    """Get cart contents."""
    if cart_id not in _carts:
        raise HTTPException(status_code=404, detail="Cart not found")
    return Cart(**_carts[cart_id])


@router.delete("/cart/{cart_id}/items/{product_id}")
async def remove_from_cart(cart_id: str, product_id: str):
    """Remove item from cart."""
    if cart_id not in _carts:
        raise HTTPException(status_code=404, detail="Cart not found")
    
    cart_data = _carts[cart_id]
    cart_data["items"] = [
        i for i in cart_data["items"] 
        if i["product_id"] != product_id
    ]
    
    return Cart(**cart_data)


@router.delete("/cart/{cart_id}")
async def clear_cart(cart_id: str):
    """Clear all items from cart."""
    if cart_id not in _carts:
        raise HTTPException(status_code=404, detail="Cart not found")
    
    _carts[cart_id]["items"] = []
    return Cart(**_carts[cart_id])