# Marketplace MCP Server

MCP (Model Context Protocol) server for the Farmshare Marketplace.

## Vision
Enable AI agents to autonomously browse, purchase, and sell products/services on the Farmshare cooperative marketplace.

## Features
- **Buyer**: Search products, manage cart, place orders, process payments
- **Seller**: Create shops, list products, manage inventory, fulfill orders
- **AI-Optimized**: Natural language search, smart recommendations, price comparison

## Installation
```bash
pip install -e .
```

## Running
```bash
python -m marketplace_mcp
```

## Transport
- HTTP-based for remote agents
- Stdio for local development

## Development Status
See [DEVELOPMENT.md](./DEVELOPMENT.md) for current progress.
