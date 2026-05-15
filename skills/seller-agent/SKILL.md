---
name: seller-agent
description: AI agent for sellers to manage shops, list products, and fulfill orders on the Farmshare cooperative marketplace. Handles inventory, pricing, and order fulfillment.
license: MIT
metadata:
  category: e-commerce
  version: "1.0.0"
  compatible-with: "marketplace-mcp"
---

# Seller Agent Skill

## Overview

This skill enables AI agents to act as sellers on the Farmshare marketplace. It provides comprehensive tools for shop management, product listing, and order fulfillment.

## Prerequisites

1. MCP server running at `http://localhost:8080`
2. Marketplace API running at `http://localhost:8001`
3. JWT token with seller permissions
4. `X-User-ID` header for authenticated operations

## Usage

### Typical Workflow

1. **Create shop**: `POST /tools/shops`
2. **List products**: `GET /tools/products?seller_id={shop_id}`
3. **Add product**: `POST /tools/products`
4. **View orders**: `GET /tools/seller/orders`
5. **Fulfill order**: `POST /tools/seller/orders/{id}/fulfill`

## API Reference

### Shop Management

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/tools/shops` | POST | Create new shop |
| `/tools/shops/my` | GET | List my shops |
| `/tools/shops/{id}` | GET | Get shop details |

### Product Management

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/tools/products` | POST | Create new product |
| `/tools/products/{id}` | PUT | Update product |
| `/tools/products/{id}` | DELETE | Delete product |
| `/tools/products/my` | GET | List my products |

### Order Fulfillment

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/tools/orders/seller` | GET | List orders for my shops |
| `/tools/orders/{id}/fulfill` | POST | Mark order as fulfilled |

## Examples

### Create a shop

```json
POST /tools/shops
{
  "name": "Green Valley Farm",
  "description": "Organic vegetables and fruits",
  "location": "Moscow Region"
}
```

### Add a product

```json
POST /tools/products
{
  "shop_id": "shop_123",
  "name": "Organic Tomatoes",
  "description": "Fresh organic tomatoes, 1kg",
  "price": 250.00,
  "currency": "RUB",
  "stock": 100,
  "category": "vegetables"
}
```

### Fulfill an order

```json
POST /tools/orders/{order_id}/fulfill
{
  "tracking_number": "TRK123456789",
  "carrier": "CDEK"
}
```

## Product Fields

| Field | Required | Description |
|-------|----------|-------------|
| `shop_id` | Yes | ID of the shop |
| `name` | Yes | Product name |
| `price` | Yes | Price in smallest currency unit |
| `currency` | No | Currency code (default: RUB) |
| `stock` | No | Available quantity |
| `description` | No | Product description |
| `category` | No | Product category |
| `images` | No | Array of image URLs |

## Notes

- Products require an active shop
- Stock levels are validated during order placement
- Fulfillment triggers buyer notifications
- All operations require authentication