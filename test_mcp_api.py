#!/usr/bin/env python3
"""
Test the API-connected MCP server
"""

import asyncio
import json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def test_mcp_with_api():
    """
    Test the MCP server that connects to the web API
    """
    # Server parameters for the API-connected MCP server
    server_params = StdioServerParameters(
        command="python",
        args=["/Users/xiejiawei/codeLearn/mcp/fastAPIMCP/task_manager_app/mcp_server_api.py"],
        env=None
    )
    
    print("🚀 Testing API-Connected MCP Server")
    print("=" * 50)
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the session
            await session.initialize()
            print("✅ MCP session initialized")
            
            # Test 1: List all tasks (should include "Fix login bug")
            print("\n📋 Listing all tasks (should show Fix login bug):")
            result = await session.call_tool("list_tasks", {})
            print("Response:", result.content[0].text)
            
            # Test 2: Create the task using MCP
            print("\n➕ Creating 'Fix login bug' task via MCP:")
            create_result = await session.call_tool("create_task", {
                "title": "Fix login bug",
                "description": "Fix critical bug in the login functionality that prevents users from authenticating",
                "priority": "high"
            })
            print("Response:", create_result.content[0].text)
            
            # Test 3: List tasks again to see the new one
            print("\n📋 Listing tasks again to verify creation:")
            result2 = await session.call_tool("list_tasks", {})
            print("Response:", result2.content[0].text)

if __name__ == "__main__":
    asyncio.run(test_mcp_with_api())