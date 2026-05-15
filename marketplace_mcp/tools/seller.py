"""
Seller tools - Product listing and order fulfillment.

MCP tools:
- create_shop: Register new shop
- list_my_shops: List seller's shops
- create_product: List new product/service
- update_product: Edit product listing
- delete_product: Remove product listing
- list_my_products: List seller's products
- fulfill_order: Mark order as shipped
"""

from typing import Optional, List
from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel, Field
from datetime import datetime

router = APIRouter(prefix="/tools", tags=["seller"])


class Shop(BaseModel):
    """Shop model."""
    id: str
    name: dict[str, str]
    description: Optional[dict[str, str]] = None
    is_active: bool = True
    created_at: Optional[datetime] = None


class ProductListing(BaseModel):
    """Product listing for sellers."""
    id: str
    shop_id: str
    name: dict[str, str]
    description: Optional[dict[str, str]] = None
    price: float
    currency: str = "RUB"
    stock: int = 0
    sku: Optional[str] = None
    is_active: bool = True


@router.post("/shops", response_model=Shop)
async def create_shop(
    name: dict[str, str],
    description: Optional[dict[str, str]] = None,
    user_id: str = Header(..., alias="X-User-ID"),
    x_auth_token: Optional[str] = Header(None, alias="X-Auth-Token"),
):
    """Create a new shop."""
    # TODO: Implement
    return Shop(id="temp-shop-id", name=name)


@router.get("/shops", response_model=List[Shop])
async def list_my_shops(
    user_id: str = Header(..., alias="X-User-ID"),
):
    """List shops owned by user."""
    # TODO: Implement
    return []


@router.post("/products", response_model=ProductListing)
async def create_product(
    shop_id: str,
    name: dict[str, str],
    description: Optional[dict[str, str]] = None,
    price: float,
    stock: int = 0,
    user_id: str = Header(..., alias="X-User-ID"),
):
    """Create a new product listing."""
    # TODO: Implement
    return ProductListing(
        id="temp-product-id",
        shop_id=shop_id,
        name=name,
        price=price,
        stock=stock,
    )


@router.put("/products/{product_id}", response_model=ProductListing)
async def update_product(
    product_id: str,
    name: Optional[dict[str, str]] = None,
    description: Optional[dict[str, str]] = None,
    price: Optional[float] = None,
    stock: Optional[int] = None,
    is_active: Optional[bool] = None,
):
    """Update product listing."""
    # TODO: Implement
    raise HTTPException(status_code=404, detail="Product not found")


@router.get("/products", response_model=List[ProductListing])
async def list_my_products(
    shop_id: Optional[str] = None,
    user_id: str = Header(..., alias="X-User-ID"),
    include_inactive: bool = False,
):
    """List products for seller's shops."""
    # TODO: Implement
    return []


@router.post("/orders/{order_id}/fulfill")
async def fulfill_order(
    order_id: str,
    tracking_number: Optional[str] = None,
    carrier: Optional[str] = None,
    user_id: str = Header(..., alias="X-User-ID"),
):
    """Mark order as shipped."""
    # TODO: Implement
    raise HTTPException(status_code=404, detail="Order not found")