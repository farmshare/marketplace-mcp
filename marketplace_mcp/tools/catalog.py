"""
Catalog tools - Product search and browsing.

MCP tools:
- search_products: Search with filters and natural language
- get_product: Get product details
- list_shops: List available shops
- list_categories: List product categories
"""

from typing import Optional, List
import re
from fastapi import APIRouter, Query, HTTPException
from pydantic import BaseModel, Field

from marketplace_mcp.client import get_client

router = APIRouter(prefix="/tools", tags=["catalog"])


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


def parse_natural_language(query: str) -> dict:
    """
    Parse natural language query into structured filters.
    
    Examples:
    - "red shoes under $100" -> {"query": "red shoes", "max_price": 100}
    - "blue jeans size 32" -> {"query": "blue jeans", "attributes": {"size": "32"}}
    """
    filters = {}
    
    # Extract price constraint: "under $X" or "below $X"
    price_match = re.search(r'(?:under|below|less than)\s*\$?(\d+)', query, re.I)
    if price_match:
        filters["max_price"] = float(price_match.group(1))
    
    # Extract price range: "$X to $Y"
    range_match = re.search(r'\$?(\d+)\s*(?:to|-)\s*\$?(\d+)', query)
    if range_match:
        filters["min_price"] = float(range_match.group(1))
        filters["max_price"] = float(range_match.group(2))
    
    return filters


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
    client = await get_client()
    
    # Build filters
    filters = {"skip": skip, "limit": limit}
    
    # Parse natural language if query provided
    if query:
        nl_filters = parse_natural_language(query)
        filters["query"] = query
        filters.update(nl_filters)
    
    if category:
        filters["category"] = category
    if shop_id:
        filters["shop_id"] = shop_id
    if min_price is not None:
        filters["min_price"] = min_price
    if max_price is not None:
        filters["max_price"] = max_price
    if in_stock:
        filters["in_stock"] = True
    
    try:
        data = await client.search_products(**filters)
        items = [
            ProductSearchResult(
                id=str(p["id"]),
                slug=p["slug"],
                name=p["name"],
                description=p.get("description"),
                price=p.get("price"),
                currency=p.get("currency", "RUB"),
                stock=p.get("stock", 0),
                shop_id=str(p.get("shop_id", "")),
                is_active=p.get("is_active", True),
            )
            for p in data.get("items", [])
        ]
        return SearchResult(
            items=items,
            total=data.get("total", 0),
            skip=skip,
            limit=limit,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {e}")


@router.get("/products/{product_id}", response_model=ProductSearchResult)
async def get_product(product_id: str):
    """Get detailed product information."""
    client = await get_client()
    
    try:
        data = await client.get_product(product_id)
        return ProductSearchResult(
            id=str(data["id"]),
            slug=data["slug"],
            name=data["name"],
            description=data.get("description"),
            price=data.get("price"),
            currency=data.get("currency", "RUB"),
            stock=data.get("stock", 0),
            shop_id=str(data.get("shop_id", "")),
            is_active=data.get("is_active", True),
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Product not found: {e}")


@router.get("/shops", response_model=List[dict])
async def list_shops(
    active_only: bool = Query(True),
    skip: int = Query(0),
    limit: int = Query(50),
):
    """List available shops."""
    client = await get_client()
    
    try:
        data = await client.list_shops(
            include_inactive=not active_only,
            skip=skip,
            limit=limit,
        )
        return data.get("items", [])
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list shops: {e}")


@router.get("/categories", response_model=List[dict])
async def list_categories():
    """List product categories."""
    # TODO: Implement via marketplace API
    return []