# Seller Agent Skill

AI agent for selling on Farmshare marketplace.

## Quick Start

```bash
# Install dependencies
pip install -e /path/to/marketplace-mcp

# Run MCP server
python -m marketplace_mcp
```

## Available Tools

- `POST /tools/shops` - Create shop
- `GET /tools/shops/my` - List my shops
- `POST /tools/products` - Add product
- `PUT /tools/products/{id}` - Update product
- `DELETE /tools/products/{id}` - Delete product
- `GET /tools/products/my` - List my products
- `GET /tools/orders/seller` - List seller orders
- `POST /tools/orders/{id}/fulfill` - Fulfill order

## Authentication

All seller operations require:
- `X-Auth-Token` header with valid JWT
- `X-User-ID` header for user context