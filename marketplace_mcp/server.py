"""
Marketplace MCP Server - Main entry point.

Provides AI agents with tools to:
- Search and browse products
- Manage shopping cart
- Place orders and process payments
- List products as a seller
- Fulfill orders
"""

import os
from fastapi import FastAPI, Depends

from marketplace_mcp.tools.catalog import router as catalog_router
from marketplace_mcp.tools.cart import router as cart_router
from marketplace_mcp.tools.orders import router as orders_router
from marketplace_mcp.tools.seller import router as seller_router
from marketplace_mcp.webhooks import router as webhooks_router
from marketplace_mcp.auth import optional_auth, AuthUser

app = FastAPI(
    title="Marketplace MCP Server",
    version="0.1.0",
    description="MCP tools for Farmshare marketplace e-commerce",
)

# Include tool routers
app.include_router(catalog_router)  # Public endpoints
app.include_router(cart_router)  # Optional auth
app.include_router(orders_router)  # Auth required
app.include_router(seller_router)  # Auth required
app.include_router(webhooks_router)  # Public endpoints

# Configuration from environment
MARKETPLACE_API_URL = os.getenv("MARKETPLACE_API_URL", "http://localhost:8001")
JWT_SECRET = os.getenv("JWT_SECRET", "")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)