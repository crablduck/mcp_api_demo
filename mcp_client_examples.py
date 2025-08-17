#!/usr/bin/env python3
"""
MCP Client Examples for Task Manager
This script demonstrates how to interact with the Task Manager MCP server programmatically
"""

import asyncio
import json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def run_mcp_client_examples():
    """
    Example of how to use MCP client to interact with Task Manager
    """
    # Server parameters for the standalone MCP server
    server_params = StdioServerParameters(
        command="python",
        args=["/Users/xiejiawei/codeLearn/mcp/fastAPIMCP/task_manager_app/mcp_server.py"],
        env=None
    )
    
    print("🚀 Starting MCP Client Examples for Task Manager")
    print("=" * 50)
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the session
            await session.initialize()
            print("✅ MCP session initialized")
            
            # Example 1: List available tools
            print("\n📋 Available MCP Tools:")
            tools = await session.list_tools()
            for tool in tools.tools:
                print(f"  - {tool.name}: {tool.description}")
            
            # Example 2: List all tasks
            print("\n📝 Listing all tasks:")
            result = await session.call_tool("list_tasks", {})
            print("Response:", result.content[0].text)
            
            # Example 3: Create a new task
            print("\n➕ Creating a new task:")
            new_task_result = await session.call_tool("create_task", {
                "title": "Implement MCP client examples",
                "description": "Create examples showing how to use MCP client with task manager",
                "priority": "high"
            })
            print("Response:", new_task_result.content[0].text)
            
            # Parse the created task to get ID
            task_data = json.loads(new_task_result.content[0].text.split("Task created successfully:\n")[1])
            task_id = task_data["id"]
            print(f"📋 Created task with ID: {task_id}")
            
            # Example 4: Update task status
            print(f"\n🔄 Updating task {task_id} status to 'in_progress':")
            update_result = await session.call_tool("update_task_status", {
                "task_id": task_id,
                "status": "in_progress"
            })
            print("Response:", update_result.content[0].text)
            
            # Example 5: Get specific task
            print(f"\n🔍 Getting details for task {task_id}:")
            get_result = await session.call_tool("get_task", {
                "task_id": task_id
            })
            print("Response:", get_result.content[0].text)
            
            # Example 6: Filter tasks by status
            print("\n🔍 Listing tasks with status 'in_progress':")
            filtered_result = await session.call_tool("list_tasks", {
                "status": "in_progress"
            })
            print("Response:", filtered_result.content[0].text)
            
            # Example 7: Update task with multiple fields
            print(f"\n✏️ Updating task {task_id} with new description:")
            update_full_result = await session.call_tool("update_task", {
                "task_id": task_id,
                "description": "Updated: Create comprehensive examples showing MCP client integration",
                "priority": "medium"
            })
            print("Response:", update_full_result.content[0].text)
            
            print("\n🎉 MCP Client Examples completed successfully!")
            print("=" * 50)

async def interactive_mcp_client():
    """
    Interactive MCP client for manual testing
    """
    server_params = StdioServerParameters(
        command="python",
        args=["/Users/xiejiawei/codeLearn/mcp/fastAPIMCP/task_manager_app/mcp_server.py"],
        env=None
    )
    
    print("🎯 Interactive MCP Client for Task Manager")
    print("Type 'help' for available commands, 'quit' to exit")
    print("=" * 50)
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            print("✅ Connected to Task Manager MCP server")
            
            # List available tools
            tools = await session.list_tools()
            tool_names = [tool.name for tool in tools.tools]
            
            while True:
                try:
                    command = input("\nMCP> ").strip()
                    
                    if command.lower() in ['quit', 'exit']:
                        break
                    elif command.lower() == 'help':
                        print("Available tools:")
                        for tool in tools.tools:
                            print(f"  {tool.name}: {tool.description}")
                        print("\nExample commands:")
                        print("  list_tasks")
                        print("  create_task {'title': 'Test task', 'priority': 'high'}")
                        print("  get_task {'task_id': '123'}")
                        continue
                    elif command.lower() == 'list_tasks':
                        result = await session.call_tool("list_tasks", {})
                        print(result.content[0].text)
                    elif command.startswith('create_task'):
                        # Simple parsing for demo - in real usage, use proper JSON parsing
                        print("Enter task details:")
                        title = input("Title: ")
                        description = input("Description (optional): ")
                        priority = input("Priority (low/medium/high): ") or "medium"
                        
                        args = {"title": title, "priority": priority}
                        if description:
                            args["description"] = description
                            
                        result = await session.call_tool("create_task", args)
                        print(result.content[0].text)
                    else:
                        print(f"Unknown command: {command}")
                        print("Type 'help' for available commands")
                        
                except KeyboardInterrupt:
                    break
                except Exception as e:
                    print(f"Error: {e}")
            
            print("\n👋 Goodbye!")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "interactive":
        asyncio.run(interactive_mcp_client())
    else:
        asyncio.run(run_mcp_client_examples())