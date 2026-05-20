#!/usr/bin/env python3
"""
Test script for the Marketplace MCP Server.
"""

import asyncio
import json
from mcp.client.stdio import stdio_client
from mcp import ClientSession, StdioServerParameters

async def test_mcp_server():
    # Server parameters: run the server.py script
    server_params = StdioServerParameters(
        command="python3",
        args=["server.py"],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the session
            await session.initialize()

            # List available tools
            tools_result = await session.list_tools()
            print("Available tools:")
            for tool in tools_result.tools:
                print(f"  - {tool.name}: {tool.description}")

            # Try to login (we don't have a real user, so we expect failure or we can use a test user)
            # Let's first try to login with invalid credentials to see the error
            print("\n--- Testing login with invalid credentials ---")
            try:
                login_result = await session.call_tool("login", {"username": "test", "password": "wrong"})
                print(f"Login result: {login_result}")
            except Exception as e:
                print(f"Login failed (expected): {e}")

            # Now, let's try to list shops without authentication (should fail)
            print("\n--- Testing list_shops without authentication ---")
            try:
                shops_result = await session.call_tool("list_shops", {})
                print(f"Shops result: {shops_result}")
            except Exception as e:
                print(f"List shops failed (expected): {e}")

            # We can't test further without a real user, but we can at least see that the server is running and the tools are available.

            print("\n--- Test completed ---")

if __name__ == "__main__":
    asyncio.run(test_mcp_server())