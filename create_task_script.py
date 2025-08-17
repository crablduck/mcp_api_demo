#!/usr/bin/env python3
"""
Script to create a new task using MCP tools and then list all tasks
"""

import asyncio
import json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def create_and_list_tasks():
    """
    Create a new task for fixing login bug and then list all tasks
    """
    # Server parameters for the standalone MCP server
    server_params = StdioServerParameters(
        command="python",
        args=["/Users/xiejiawei/codeLearn/mcp/fastAPIMCP/task_manager_app/mcp_server.py"],
        env=None
    )
    
    print("🚀 Creating new task: 'Fix login bug'")
    print("=" * 50)
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the session
            await session.initialize()
            print("✅ MCP session initialized")
            
            # Create the new task with specified details
            print("\n➕ Creating task: 'Fix login bug'")
            new_task_result = await session.call_tool("create_task", {
                "title": "Fix login bug",
                "description": "Fix critical bug in the login functionality that prevents users from authenticating",
                "priority": "high"
            })
            print("✅ Task created successfully!")
            print(new_task_result.content[0].text)
            
            # List all tasks to show the updated task list
            print("\n📋 Updated task list:")
            print("-" * 30)
            list_result = await session.call_tool("list_tasks", {})
            tasks_json = json.loads(list_result.content[0].text)
            
            # Format the output nicely
            for i, task in enumerate(tasks_json, 1):
                print(f"\n{i}. Task ID: {task['id']}")
                print(f"   Title: {task['title']}")
                print(f"   Description: {task.get('description', 'No description')}")
                print(f"   Status: {task['status']}")
                print(f"   Priority: {task['priority']}")
                print(f"   Created: {task['created_at']}")
            
            print(f"\n🎉 Total tasks: {len(tasks_json)}")
            print("=" * 50)

if __name__ == "__main__":
    asyncio.run(create_and_list_tasks())