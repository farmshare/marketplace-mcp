#!/usr/bin/env python3
"""
Example script: Add multiple products to a shop.

Usage: python add-products.py "Product Name|Price|Stock" [more products...]
"""

import sys
import json
import httpx
import asyncio

MCP_URL = "http://localhost:8080"


async def add_products(products_data: list[str], auth_token: str):
    """Add products to the authenticated user's shop."""
    headers = {"X-Auth-Token": auth_token}
    
    async with httpx.AsyncClient() as client:
        for product_str in products_data:
            parts = product_str.split("|")
            if len(parts) < 3:
                print(f"Skipping invalid: {product_str}")
                continue
            
            name, price, stock = parts[0], float(parts[1]), int(parts[2])
            
            response = await client.post(
                f"{MCP_URL}/tools/products",
                headers=headers,
                json={
                    "name": name,
                    "price": price,
                    "stock": stock,
                    "description": "",
                    "shop_id": "your-shop-id"  # Replace with actual shop ID
                }
            )
            
            if response.status_code == 200:
                product = response.json()
                print(f"Added: {product['name']} (ID: {product['id']})")
            else:
                print(f"Failed: {name} - {response.text}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print('Usage: python add-products.py "Name|Price|Stock" [more...]')
        sys.exit(1)
    
    products = sys.argv[1:]
    auth_token = input("Enter auth token: ")
    asyncio.run(add_products(products, auth_token))