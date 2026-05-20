#!/usr/bin/env python3
"""
Marketplace MCP Server
Provides MCP tools for interacting with the MarketCoop marketplace API.
"""

import json
import logging
from typing import Any, Dict, List, Optional

import httpx
from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server
from mcp.types import (
    CallToolRequest,
    CallToolResult,
    ListToolsRequest,
    ListToolsResult,
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource,
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Marketplace API base URL
MARKETPLACE_API_BASE = "http://localhost:8000/v1"

class MarketplaceMCPServer:
    def __init__(self):
        self.server = Server("marketplace-mcp")
        self.client = httpx.AsyncClient()
        self.token = None  # JWT token for authentication
        self.setup_handlers()

    def setup_handlers(self):
        @self.server.list_tools()
        async def handle_list_tools() -> ListToolsResult:
            return ListToolsResult(
                tools=[
                    # Authentication
                    Tool(
                        name="login",
                        description="Login to the marketplace API and obtain a JWT token",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "username": {"type": "string", "description": "Username or email"},
                                "password": {"type": "string", "description": "Password"}
                            },
                            "required": ["username", "password"]
                        }
                    ),
                    Tool(
                        name="logout",
                        description="Logout and clear the JWT token",
                        inputSchema={
                            "type": "object",
                            "properties": {}
                        }
                    ),
                    # Shop Management
                    Tool(
                        name="create_shop",
                        description="Create a new shop in the marketplace",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "name": {"type": "string", "description": "Shop name"},
                                "slug": {"type": "string", "description": "Shop slug (unique identifier)"},
                                "description": {"type": "string", "description": "Shop description"},
                                "organization_id": {"type": "string", "description": "Organization UUID"},
                                "division_id": {"type": "string", "description": "Division UUID"},
                                "is_active": {"type": "boolean", "description": "Whether shop is active", "default": True}
                            },
                            "required": ["name", "slug", "organization_id"]
                        }
                    ),
                    Tool(
                        name="list_shops",
                        description="List shops with optional filtering",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "skip": {"type": "integer", "description": "Pagination offset", "default": 0},
                                "limit": {"type": "integer", "description": "Max results per page", "default": 100},
                                "include_inactive": {"type": "boolean", "description": "Include deactivated shops", "default": False}
                            }
                        }
                    ),
                    Tool(
                        name="get_shop",
                        description="Get details of a specific shop",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "identifier": {"type": "string", "description": "Shop UUID or slug"}
                            },
                            "required": ["identifier"]
                        }
                    ),
                    Tool(
                        name="update_shop",
                        description="Update an existing shop",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "identifier": {"type": "string", "description": "Shop UUID or slug"},
                                "name": {"type": "string", "description": "Shop name"},
                                "slug": {"type": "string", "description": "Shop slug"},
                                "description": {"type": "string", "description": "Shop description"},
                                "organization_id": {"type": "string", "description": "Organization UUID"},
                                "division_id": {"type": "string", "description": "Division UUID"},
                                "is_active": {"type": "boolean", "description": "Whether shop is active"}
                            },
                            "required": ["identifier"]
                        }
                    ),
                    Tool(
                        name="delete_shop",
                        description="Deactivate a shop (soft delete)",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "identifier": {"type": "string", "description": "Shop UUID or slug"}
                            },
                            "required": ["identifier"]
                        }
                    ),
                    # Product Management
                    Tool(
                        name="create_product",
                        description="Create a new product in the marketplace",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "name": {"type": "string", "description": "Product name"},
                                "slug": {"type": "string", "description": "Product slug (unique identifier)"},
                                "description": {"type": "string", "description": "Product description"},
                                "shop_id": {"type": "string", "description": "Shop UUID"},
                                "category_id": {"type": "string", "description": "Category UUID"},
                                "price": {"type": "number", "description": "Product price"},
                                "sku": {"type": "string", "description": "Stock Keeping Unit"},
                                "track_inventory": {"type": "boolean", "description": "Whether to track inventory", "default": True},
                                "quantity": {"type": "integer", "description": "Initial quantity", "default": 0},
                                "is_active": {"type": "boolean", "description": "Whether product is active", "default": True}
                            },
                            "required": ["name", "slug", "shop_id"]
                        }
                    ),
                    Tool(
                        name="list_products",
                        description="List products with optional filtering",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "skip": {"type": "integer", "description": "Pagination offset", "default": 0},
                                "limit": {"type": "integer", "description": "Max results per page", "default": 100},
                                "include_inactive": {"type": "boolean", "description": "Include deactivated products", "default": False},
                                "shop_id": {"type": "string", "description": "Filter by shop ID"},
                "category_id": {"type": "string", "description": "Filter by category ID"}
                            }
                        }
                    ),
                    Tool(
                        name="get_product",
                        description="Get details of a specific product",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "identifier": {"type": "string", "description": "Product UUID or slug"}
                            },
                            "required": ["identifier"]
                        }
                    ),
                    Tool(
                        name="update_product",
                        description="Update an existing product",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "identifier": {"type": "string", "description": "Product UUID or slug"},
                                "name": {"type": "string", "description": "Product name"},
                                "slug": {"type": "string", "description": "Product slug"},
                                "description": {"type": "string", "description": "Product description"},
                                "shop_id": {"type": "string", "description": "Shop UUID"},
                                "category_id": {"type": "string", "description": "Category UUID"},
                                "price": {"type": "number", "description": "Product price"},
                                "sku": {"type": "string", "description": "Stock Keeping Unit"},
                                "track_inventory": {"type": "boolean", "description": "Whether to track inventory"},
                                "quantity": {"type": "integer", "description": "Quantity"},
                                "is_active": {"type": "boolean", "description": "Whether product is active"}
                            },
                            "required": ["identifier"]
                        }
                    ),
                    Tool(
                        name="delete_product",
                        description="Deactivate a product (soft delete)",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "identifier": {"type": "string", "description": "Product UUID or slug"}
                            },
                            "required": ["identifier"]
                        }
                    ),
                    # Order Management (Buyer Tools)
                    Tool(
                        name="create_order",
                        description="Create a new order from cart",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "customer_info": {"type": "object", "description": "Customer information"},
                                "items": {
                                    "type": "array",
                                    "items": {
                                        "type": "object",
                                        "properties": {
                                            "product_id": {"type": "string"},
                                            "quantity": {"type": "integer"},
                                            "price": {"type": "number"}
                                        },
                                        "required": ["product_id", "quantity"]
                                    }
                                },
                                "shipping_address": {"type": "object", "description": "Shipping address"},
                                "billing_address": {"type": "object", "description": "Billing address"},
                                "payment_method": {"type": "string", "description": "Payment method"}
                            },
                            "required": ["items"]
                        }
                    ),
                    Tool(
                        name="get_order",
                        description="Get details of a specific order",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "identifier": {"type": "string", "description": "Order UUID"}
                            },
                            "required": ["identifier"]
                        }
                    ),
                    Tool(
                        name="list_orders",
                        description="List orders with optional filtering",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "skip": {"type": "integer", "description": "Pagination offset", "default": 0},
                                "limit": {"type": "integer", "description": "Max results per page", "default": 100},
                                "customer_id": {"type": "string", "description": "Filter by customer ID"},
                                "status": {"type": "string", "description": "Filter by order status"}
                            }
                        }
                    ),
                    Tool(
                        name="initiate_payment",
                        description="Mark an order as paid (payment initiation)",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "identifier": {"type": "string", "description": "Order UUID"}
                            },
                            "required": ["identifier"]
                        }
                    ),
                    # Order Fulfillment (Seller Tool)
                    Tool(
                        name="fulfill_order",
                        description="Fulfill an order (mark as paid if not already, and prepare for shipping)",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "identifier": {"type": "string", "description": "Order UUID"}
                            },
                            "required": ["identifier"]
                        }
                    ),
                ]
            )

        @self.server.call_tool()
        async def handle_call_tool(request: CallToolRequest) -> CallToolResult:
            tool_name = request.params.name
            arguments = request.params.arguments or {}

            try:
                if tool_name == "login":
                    result = await self.login(arguments)
                elif tool_name == "logout":
                    result = await self.logout(arguments)
                elif tool_name == "create_shop":
                    result = await self.create_shop(arguments)
                elif tool_name == "list_shops":
                    result = await self.list_shops(arguments)
                elif tool_name == "get_shop":
                    result = await self.get_shop(arguments)
                elif tool_name == "update_shop":
                    result = await self.update_shop(arguments)
                elif tool_name == "delete_shop":
                    result = await self.delete_shop(arguments)
                elif tool_name == "create_product":
                    result = await self.create_product(arguments)
                elif tool_name == "list_products":
                    result = await self.list_products(arguments)
                elif tool_name == "get_product":
                    result = await self.get_product(arguments)
                elif tool_name == "update_product":
                    result = await self.update_product(arguments)
                elif tool_name == "delete_product":
                    result = await self.delete_product(arguments)
                elif tool_name == "create_order":
                    result = await self.create_order(arguments)
                elif tool_name == "get_order":
                    result = await self.get_order(arguments)
                elif tool_name == "list_orders":
                    result = await self.list_orders(arguments)
                elif tool_name == "initiate_payment":
                    result = await self.initiate_payment(arguments)
                elif tool_name == "fulfill_order":
                    result = await self.fulfill_order(arguments)
                else:
                    raise ValueError(f"Unknown tool: {tool_name}")

                return CallToolResult(
                    content=[TextContent(type="text", text=json.dumps(result, indent=2))]
                )
            except Exception as e:
                logger.error(f"Error calling tool {tool_name}: {e}")
                return CallToolResult(
                    content=[TextContent(type="text", text=f"Error: {str(e)}")],
                    isError=True
                )

    def _get_headers(self) -> Dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    async def login(self, args: Dict[str, Any]) -> Dict[str, Any]:
        response = await self.client.post(
            f"{MARKETPLACE_API_BASE}/token",
            json=args
        )
        response.raise_for_status()
        data = response.json()
        # Assuming the token is in the 'access_token' field
        self.token = data.get("access_token")
        if not self.token:
            # Maybe the token is directly the response?
            if isinstance(data, str):
                self.token = data
            else:
                # Try to find a token field
                for key in ["token", "access_token", "jwt"]:
                    if key in data:
                        self.token = data[key]
                        break
        logger.info("Login successful, token acquired")
        return {"message": "Login successful", "token": self.token}

    async def logout(self, args: Dict[str, Any]) -> Dict[str, Any]:
        self.token = None
        return {"message": "Logout successful"}

    async def _request(self, method: str, endpoint: str, **kwargs) -> Any:
        url = f"{MARKETPLACE_API_BASE}{endpoint}"
        headers = self._get_headers()
        # Merge headers
        if "headers" in kwargs:
            kwargs["headers"].update(headers)
        else:
            kwargs["headers"] = headers

        response = await self.client.request(method, url, **kwargs)
        response.raise_for_status()
        return response.json()

    async def create_shop(self, args: Dict[str, Any]) -> Dict[str, Any]:
        return await self._request("POST", "/shop", json=args)

    async def list_shops(self, args: Dict[str, Any]) -> Dict[str, Any]:
        return await self._request("GET", "/shop", params=args)

    async def get_shop(self, args: Dict[str, Any]) -> Dict[str, Any]:
        identifier = args.pop("identifier")
        return await self._request("GET", f"/shop/{identifier}")

    async def update_shop(self, args: Dict[str, Any]) -> Dict[str, Any]:
        identifier = args.pop("identifier")
        return await self._request("PUT", f"/shop/{identifier}", json=args)

    async def delete_shop(self, args: Dict[str, Any]) -> Dict[str, Any]:
        identifier = args.pop("identifier")
        return await self._request("DELETE", f"/shop/{identifier}")

    async def create_product(self, args: Dict[str, Any]) -> Dict[str, Any]:
        return await self._request("POST", "/product", json=args)

    async def list_products(self, args: Dict[str, Any]) -> Dict[str, Any]:
        return await self._request("GET", "/product", params=args)

    async def get_product(self, args: Dict[str, Any]) -> Dict[str, Any]:
        identifier = args.pop("identifier")
        return await self._request("GET", f"/product/{identifier}")

    async def update_product(self, args: Dict[str, Any]) -> Dict[str, Any]:
        identifier = args.pop("identifier")
        return await self._request("PUT", f"/product/{identifier}", json=args)

    async def delete_product(self, args: Dict[str, Any]) -> Dict[str, Any]:
        identifier = args.pop("identifier")
        return await self._request("DELETE", f"/product/{identifier}")

    async def create_order(self, args: Dict[str, Any]) -> Dict[str, Any]:
        return await self._request("POST", "/order", json=args)

    async def get_order(self, args: Dict[str, Any]) -> Dict[str, Any]:
        identifier = args.pop("identifier")
        return await self._request("GET", f"/order/{identifier}")

    async def list_orders(self, args: Dict[str, Any]) -> Dict[str, Any]:
        return await self._request("GET", "/order", params=args)

    async def initiate_payment(self, args: Dict[str, Any]) -> Dict[str, Any]:
        identifier = args.pop("identifier")
        return await self._request("POST", f"/order/{identifier}/paid", json={})

    async def fulfill_order(self, args: Dict[str, Any]) -> Dict[str, Any]:
        identifier = args.pop("identifier")
        # First, check if the order is paid by getting it
        order = await self._request("GET", f"/order/{identifier}")
        if not order.get("is_paid", False):
            # If not paid, mark as paid
            await self._request("POST", f"/order/{identifier}/paid", json={})
            # Refresh the order
            order = await self._request("GET", f"/order/{identifier}")
        
        # Create a shipping record for fulfillment
        # Extract necessary info from the order
        shop_id = order.get("shop_id")
        # Calculate totals from order items
        total_items = sum(item.get("quantity", 0) for item in order.get("items", []))
        total_cost = sum(item.get("price", 0) * item.get("quantity", 0) for item in order.get("items", []))
        
        # Generate a simple shipping number (in a real system, this would be more sophisticated)
        shipping_number = f"SHIP-{identifier[:8]}"
        
        shipping_data = {
            "number": shipping_number,
            "notes": f"Fulfillment for order {identifier}",
            "total_items": total_items,
            "total_cost": total_cost,
            "currency": "RUB",
            "shop_id": shop_id,
            "invoice_id": identifier,  # The order ID
            # Note: We're not setting carrier_id, tracking_id, etc. as they may not be known yet
        }
        
        # Create the shipping record
        shipping = await self._request("POST", "/shipping", json=shipping_data)
        shipping_id = shipping.get("id")
        
        # Update shipping status to indicate processing has begun
        if shipping_id:
            await self._request("POST", f"/shipping/{shipping_id}/status", json={"status": "processed"})
        
        # Return both the order and shipping info
        return {
            "order": order,
            "shipping": shipping,
            "message": "Order fulfilled successfully. Shipping record created and marked as processed."
        }

    async def run(self):
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                InitializationOptions(
                    server_name="marketplace-mcp",
                    server_version="0.1.0",
                    capabilities=self.server.get_capabilities(
                        notification_options=None,
                        experimental_capabilities=None,
                    ),
                ),
            )

async def main():
    server = MarketplaceMCPServer()
    await server.run()

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())