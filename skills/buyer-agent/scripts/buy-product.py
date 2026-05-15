#!/usr/bin/env python3
"""
Example script: Buy a product on the marketplace.

Usage: python buy-product.py "search query" [quantity]
"""

import sys
import httpx
import asyncio

MCP_URL = "http://localhost:8080"


async def buy_product(query: str, quantity: int = 1):
    """Search and buy a product by query."""
    async with httpx.AsyncClient() as client:
        # Search products
        response = await client.post(
            f"{MCP_URL}/tools/search",
            json={"query": query}
        )
        products = response.json()
        
        if not products.get("items"):
            print(f"No products found for: {query}")
            return
        
        product = products["items"][0]
        product_id = product["id"]
        
        # Create cart
        response = await client.post(f"{MCP_URL}/tools/cart")
        cart = response.json()
        cart_id = cart["id"]
        
        # Add to cart
        await client.post(
            f"{MCP_URL}/tools/cart/{cart_id}/add",
            json={"product_id": product_id, "quantity": quantity}
        )
        
        # Create order
        response = await client.post(
            f"{MCP_URL}/tools/orders",
            json={"cart_id": cart_id}
        )
        order = response.json()
        
        print(f"Order created: {order['id']}")
        print(f"Total: {order['total']} {order['currency']}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python buy-product.py 'search query' [quantity]")
        sys.exit(1)
    
    query = sys.argv[1]
    quantity = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    asyncio.run(buy_product(query, quantity))