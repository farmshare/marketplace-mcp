"""
Marketplace API client.

HTTP client for communicating with the marketplace backend.
"""

import os
from typing import Optional, Dict, Any
import httpx
from pydantic import BaseModel


class MarketplaceClient:
    """HTTP client for marketplace API."""
    
    def __init__(
        self,
        base_url: str = None,
        auth_token: Optional[str] = None,
        timeout: float = 30.0,
    ):
        self.base_url = base_url or os.getenv(
            "MARKETPLACE_API_URL", 
            "http://localhost:8001"
        ).rstrip("/")
        self.auth_token = auth_token
        self.timeout = timeout
        
        self._client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=timeout,
        )
    
    def set_auth(self, token: str):
        """Set authentication token."""
        self.auth_token = token
        self._client.headers["Authorization"] = f"Bearer {token}"
    
    async def _request(
        self, 
        method: str, 
        path: str, 
        **kwargs
    ) -> Dict[str, Any]:
        """Make HTTP request with auth."""
        headers = kwargs.pop("headers", {})
        if self.auth_token:
            headers["Authorization"] = f"Bearer {self.auth_token}"
        
        response = await self._client.request(
            method, path, headers=headers, **kwargs
        )
        response.raise_for_status()
        return response.json()
    
    # Product endpoints
    async def search_products(self, **filters) -> Dict[str, Any]:
        """Search products with filters."""
        return await self._request("POST", "/v1/products/search", json=filters)
    
    async def get_product(self, identifier: str) -> Dict[str, Any]:
        """Get product by ID or slug."""
        return await self._request("GET", f"/v1/products/{identifier}")
    
    async def list_shops(self, **filters) -> Dict[str, Any]:
        """List shops."""
        return await self._request("GET", "/v1/shops", params=filters)
    
    async def list_products(self, **filters) -> Dict[str, Any]:
        """List products."""
        return await self._request("GET", "/v1/products", params=filters)
    
    # Order endpoints
    async def create_order(self, order_data: Dict) -> Dict[str, Any]:
        """Create new order."""
        return await self._request("POST", "/v1/orders", json=order_data)
    
    async def get_order(self, order_id: str) -> Dict[str, Any]:
        """Get order details."""
        return await self._request("GET", f"/v1/orders/{order_id}")
    
    async def list_orders(self, **filters) -> Dict[str, Any]:
        """List orders."""
        return await self._request("GET", "/v1/orders", params=filters)
    
    # Shop/Product management (seller)
    async def create_shop(self, shop_data: Dict) -> Dict[str, Any]:
        """Create new shop."""
        return await self._request("POST", "/v1/shops", json=shop_data)
    
    async def create_product(self, product_data: Dict) -> Dict[str, Any]:
        """Create new product."""
        return await self._request("POST", "/v1/products", json=product_data)
    
    async def update_product(
        self, identifier: str, product_data: Dict
    ) -> Dict[str, Any]:
        """Update product."""
        return await self._request(
            "PUT", f"/v1/products/{identifier}", json=product_data
        )
    
    async def close(self):
        """Close HTTP client."""
        await self._client.aclose()


# Global client instance
_client: Optional[MarketplaceClient] = None


async def get_client() -> MarketplaceClient:
    """Get or create global client instance."""
    global _client
    if _client is None:
        _client = MarketplaceClient()
    return _client