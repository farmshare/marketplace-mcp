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
from fastapi import APIRouter, HTTPException, Header, Depends
from pydantic import BaseModel, Field
from datetime import datetime

from marketplace_mcp.client import get_client
from marketplace_mcp.auth import AuthUser, require_auth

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
    user: AuthUser = Depends(require_auth),
):
    """Create a new shop."""
    client = await get_client()
    
    shop_data = {
        "title": name,
        "description": description,
        "organization_id": user.organization_id,
    }
    
    try:
        data = await client.create_shop(shop_data)
        return Shop(
            id=str(data["id"]),
            name=data["title"],
            description=data.get("description"),
            is_active=data.get("is_active", True),
            created_at=data.get("created_at"),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create shop: {e}")


@router.get("/shops", response_model=List[Shop])
async def list_my_shops(
    user: AuthUser = Depends(require_auth),
):
    """List shops owned by user."""
    # TODO: Filter by organization_id
    return []


@router.post("/products", response_model=ProductListing)
async def create_product(
    shop_id: str,
    name: dict[str, str],
    description: Optional[dict[str, str]] = None,
    price: float = 0,
    stock: int = 0,
    sku: Optional[str] = None,
    user: AuthUser = Depends(require_auth),
):
    """Create a new product listing."""
    client = await get_client()
    
    product_data = {
        "shop_id": shop_id,
        "name": name,
        "description": description,
        "price": price,
        "stock": stock,
        "sku": sku,
    }
    
    try:
        data = await client.create_product(product_data)
        return ProductListing(
            id=str(data["id"]),
            shop_id=str(data["shop_id"]),
            name=data["name"],
            description=data.get("description"),
            price=data.get("price", 0),
            stock=data.get("stock", 0),
            sku=data.get("sku"),
            is_active=data.get("is_active", True),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create product: {e}")


@router.put("/products/{product_id}", response_model=ProductListing)
async def update_product(
    product_id: str,
    name: Optional[dict[str, str]] = None,
    description: Optional[dict[str, str]] = None,
    price: Optional[float] = None,
    stock: Optional[int] = None,
    is_active: Optional[bool] = None,
    sku: Optional[str] = None,
    user: AuthUser = Depends(require_auth),
):
    """Update product listing."""
    client = await get_client()
    
    update_data = {
        "name": name,
        "description": description,
        "price": price,
        "stock": stock,
        "is_active": is_active,
        "sku": sku,
    }
    
    try:
        data = await client.update_product(product_id, update_data)
        return ProductListing(
            id=str(data["id"]),
            shop_id=str(data["shop_id"]),
            name=data["name"],
            description=data.get("description"),
            price=data.get("price", 0),
            stock=data.get("stock", 0),
            sku=data.get("sku"),
            is_active=data.get("is_active", True),
        )
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Product not found: {e}")


@router.delete("/products/{product_id}")
async def delete_product(
    product_id: str,
    user: AuthUser = Depends(require_auth),
):
    """Delete product listing."""
    # TODO: Implement via API
    raise HTTPException(status_code=501, detail="Not implemented yet")


@router.get("/products", response_model=List[ProductListing])
async def list_my_products(
    shop_id: Optional[str] = None,
    user: AuthUser = Depends(require_auth),
    include_inactive: bool = False,
):
    """List products for seller's shops."""
    client = await get_client()
    
    try:
        filters = {"include_inactive": include_inactive}
        if shop_id:
            filters["shop_id"] = shop_id
        
        data = await client.list_products(**filters)
        return [
            ProductListing(
                id=str(p["id"]),
                shop_id=str(p["shop_id"]),
                name=p["name"],
                description=p.get("description"),
                price=p.get("price", 0),
                stock=p.get("stock", 0),
                sku=p.get("sku"),
                is_active=p.get("is_active", True),
            )
            for p in data.get("items", [])
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list products: {e}")


@router.post("/orders/{order_id}/fulfill")
async def fulfill_order(
    order_id: str,
    tracking_number: Optional[str] = None,
    carrier: Optional[str] = None,
    user: AuthUser = Depends(require_auth),
):
    """Mark order as shipped."""
    # TODO: Implement via API
    raise HTTPException(status_code=501, detail="Not implemented yet")