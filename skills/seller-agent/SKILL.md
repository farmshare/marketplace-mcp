---
name: seller-agent
description: AI agent for selling products on the Farmshare cooperative marketplace. Creates shops, manages inventory, lists products, and fulfills orders.
license: MIT
metadata:
  category: e-commerce
  version: "1.0.0"
  compatible-with: "marketplace-mcp"
---

# Seller Agent Skill

## Overview

This skill enables AI agents to act as sellers on the Farmshare marketplace. It provides tools for shop creation, product management, inventory control, and order fulfillment.

## Prerequisites

1. MCP server running at `http://localhost:8080`
2. Marketplace API running at `http://localhost:8001`
3. JWT token for authenticated operations (required for seller tools)

## Usage

### Typical Workflow

1. **Create shop**: `POST /tools/shops`
2. **Add products**: `POST /tools/products`
3. **Manage inventory**: `PUT /tools/products/{id}`
4. **Process orders**: `POST /tools/orders/{id}/fulfill`

## API Reference

### Shop Tools

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/tools/shops` | POST | Create new shop |
| `/tools/shops/me` | GET | List my shops |

### Product Tools

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/tools/products` | POST | Create new product |
| `/tools/products/{id}` | PUT | Update product |
| `/tools/products/{id}` | DELETE | Delete product |
| `/tools/products/me` | GET | List my products |

### Order Tools

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/tools/orders/fulfill/{id}` | POST | Mark order as fulfilled |

## Examples

### Create a shop

```json
POST /tools/shops
{
  "name": "Organic Farm Co.",
  "description": "Fresh organic produce from our farm to your table",
  "location": "Moscow Region",
  "currency": "RUB"
}
```

### Add a product

```json
POST /tools/products
{
  "name": "Organic Tomatoes",
  "description": "Fresh tomatoes grown without pesticides",
  "price": 150.00,
  "currency": "RUB",
  "stock": 100,
  "category": "vegetables",
  "shop_id": "shop_123"
}
```

### Update product stock

```json
PUT /tools/products/{product_id}
{
  "stock": 75,
  "price": 140.00
}
```

### Fulfill order

```json
POST /tools/orders/fulfill/{order_id}
{
  "tracking_number": "TRK123456",
  "carrier": "CDEK"
}
```

## Product Schema

| Field | Required | Type | Description |
|-------|----------|------|-------------|
| `name` | Yes | string | Product name |
| `description` | No | string | Product description |
| `price` | Yes | number | Price per unit |
| `currency` | No | string | Currency code (default: RUB) |
| `stock` | Yes | integer | Available stock |
| `category` | No | string | Product category |
| `shop_id` | Yes | string | Seller's shop ID |

## Shop Schema

| Field | Required | Type | Description |
|-------|----------|------|-------------|
| `name` | Yes | string | Shop name |
| `description` | No | string | Shop description |
| `location` | No | string | Shop location |
| `currency` | No | string | Shop currency (default: RUB) |

## Notes

- All seller operations require authentication
- Products must belong to a shop owned by the authenticated user
- Stock levels affect availability in buyer search
- Order fulfillment updates order status to "shipped"