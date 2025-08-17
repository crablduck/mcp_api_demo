#!/usr/bin/env python3
"""
Create a high priority 'Fix login bug' task using MCP
"""
import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def create_login_bug_task():
    """Create the 'Fix login bug' task with high priority"""
    server_params = StdioServerParameters(
        command="python",
        args=["/Users/xiejiawei/codeLearn/mcp/fastAPIMCP/task_manager_app/mcp_server.py"],
        env=None
    )
    
    print("🐛 Creating 'Fix login bug' task with high priority via MCP")
    print("=" * 50)
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            print("✅ MCP session initialized")
            
            # Create the high priority login bug task
            result = await session.call_tool("create_task", {
                "title": "Fix login bug",
                "description": "Critical bug preventing users from logging in",
                "priority": "high"
            })
            
            print("📋 Task created:")
            print(result.content[0].text)
            
            # List all tasks to show the new task
            print("\n📝 All tasks after creation:")
            all_tasks = await session.call_tool("list_tasks", {})
            print(all_tasks.content[0].text)

if __name__ == "__main__":
    asyncio.run(create_login_bug_task())