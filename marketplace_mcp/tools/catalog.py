"""
Catalog tools - Product search and browsing.

MCP tools:
- search_products: Search with filters and natural language
- get_product: Get product details
- list_shops: List available shops
- list_categories: List product categories
"""

from typing import Optional, List
from fastapi import APIRouter, Query, HTTPException
from pydantic import BaseModel, Field
from enum import Enum

router = APIRouter(prefix="/tools", tags=["catalog"])

# Re-exported schema based on marketplace schemas
class LocalizedString(BaseModel):
    """Localized string with ISO language codes."""
    __root__: dict[str, str]

class ProductSearchResult(BaseModel):
    """Product search result."""
    id: str
    slug: str
    name: dict[str, str]
    description: Optional[dict[str, str]] = None
    price: Optional[float] = None
    currency: str = "RUB"
    stock: int = 0
    shop_id: str
    shop_name: Optional[str] = None
    is_active: bool = True

class SearchResult(BaseModel):
    """Paginated search result."""
    items: List[ProductSearchResult]
    total: int
    skip: int
    limit: int


@router.get("/search", response_model=SearchResult)
async def search_products(
    query: Optional[str] = Query(None, description="Search query (natural language supported)"),
    category: Optional[str] = Query(None, description="Category slug filter"),
    shop_id: Optional[str] = Query(None, description="Shop UUID filter"),
    min_price: Optional[float] = Query(None, description="Minimum price"),
    max_price: Optional[float] = Query(None, description="Maximum price"),
    in_stock: Optional[bool] = Query(None, description="Only items in stock"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
):
    """
    Search products with filters.
    
    Supports natural language queries like "red shoes under $100".
    """
    # TODO: Implement search via marketplace API
    return SearchResult(items=[], total=0, skip=skip, limit=limit)


@router.get("/products/{product_id}", response_model=ProductSearchResult)
async def get_product(
    product_id: str,
):
    """Get detailed product information."""
    # TODO: Implement via marketplace API
    raise HTTPException(status_code=404, detail="Product not found")


@router.get("/shops", response_model=List[dict])
async def list_shops(
    active_only: bool = Query(True),
    skip: int = Query(0),
    limit: int = Query(50),
):
    """List available shops."""
    # TODO: Implement via marketplace API
    return []


@router.get("/categories", response_model=List[dict])
async def list_categories():
    """List product categories."""
    # TODO: Implement via marketplace API
    return []