# Buyer Agent Skill

AI agent for purchasing on Farmshare marketplace.

## Quick Start

```bash
# Install dependencies
pip install -e /path/to/marketplace-mcp

# Run MCP server
python -m marketplace_mcp
```

## Search Examples

| Query | Filters Applied |
|-------|-----------------|
| `"apples under $5"` | category=apples, max_price=5 |
| `"organic vegetables"` | category=vegetables, tags=organic |
| `"cheapest milk"` | category=dairy, sort=price_asc |

## Available Tools

- `POST /tools/search` - NLP product search
- `GET /tools/products` - List products
- `GET /tools/shops` - List shops
- `POST /tools/cart` - Create cart
- `POST /tools/cart/{id}/add` - Add item
- `GET /tools/cart/{id}` - View cart
- `POST /tools/orders` - Place order
- `POST /tools/orders/{id}/pay` - Pay order