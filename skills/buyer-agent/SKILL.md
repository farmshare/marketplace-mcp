---
name: buyer-agent
description: AI agent for browsing, purchasing, and tracking orders on the Farmshare cooperative marketplace. Uses natural language search, manages cart, processes payments, and handles order lifecycle.
license: MIT
metadata:
  category: e-commerce
  version: "1.0.0"
  compatible-with: "marketplace-mcp"
---

# Buyer Agent Skill

## Overview

This skill enables AI agents to act as buyers on the Farmshare marketplace. It provides comprehensive tools for product discovery, cart management, and order processing.

## Prerequisites

1. MCP server running at `http://localhost:8080`
2. Marketplace API running at `http://localhost:8001`
3. Optional: JWT token for authenticated operations

## Usage

### Product Discovery

Natural language search is supported:

```
"Find red apples under $5"
"Show organic vegetables under 100 rubles"
"Search for dairy products"
```

### Typical Workflow

1. **Browse products**: `GET /tools/products?search=red apples`
2. **View shops**: `GET /tools/shops`
3. **Add to cart**: `POST /tools/cart/add`
4. **Create order**: `POST /tools/orders`
5. **Pay**: `POST /tools/orders/{id}/pay`

## API Reference

### Catalog Tools

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/tools/search` | POST | Natural language product search |
| `/tools/products` | GET | List products with filters |
| `/tools/products/{id}` | GET | Get product details |
| `/tools/shops` | GET | List shops |

### Cart Tools

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/tools/cart` | POST | Create new cart |
| `/tools/cart/{id}/add` | POST | Add item to cart |
| `/tools/cart/{id}/remove` | POST | Remove item from cart |
| `/tools/cart/{id}` | GET | View cart |

### Order Tools

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/tools/orders` | POST | Create order from cart |
| `/tools/orders/{id}` | GET | Get order details |
| `/tools/orders` | GET | List user orders |
| `/tools/orders/{id}/pay` | POST | Initiate payment |

## Examples

### Search for products under a price

```json
POST /tools/search
{
  "query": "organic tomatoes under $10"
}
```

### Add item to cart

```json
POST /tools/cart/{cart_id}/add
{
  "product_id": "prod_123",
  "quantity": 2
}
```

### Place order

```json
POST /tools/orders
{
  "cart_id": "cart_abc123"
}
```

## Error Handling

Common errors:
- `400` - Invalid request or insufficient stock
- `404` - Product or cart not found
- `401` - Authentication required
- `500` - Server error

## Notes

- Cart reservations expire after 5 minutes
- Stock is reserved during checkout
- Supports both Stripe and crypto payments