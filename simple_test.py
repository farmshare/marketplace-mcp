#!/usr/bin/env python3
"""
Simple test to verify the MCP server can be instantiated and tools listed.
"""

import asyncio
import sys
import os

# Add the current directory to the path so we can import server
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

async def test_server():
    try:
        from server import MarketplaceMCPServer
        server = MarketplaceMCPServer()
        print("✓ Server instantiated successfully")
        
        # Test that we can access the tools (this would normally happen via MCP protocol)
        # We'll just verify the server object has the expected attributes
        assert hasattr(server, 'server')
        assert hasattr(server, 'client')
        assert hasattr(server, 'token')
        print("✓ Server has required attributes")
        
        print("✓ All basic tests passed")
        return True
    except Exception as e:
        print(f"✗ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    result = asyncio.run(test_server())
    sys.exit(0 if result else 1)