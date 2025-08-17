#!/usr/bin/env python3
"""
创建一个 'crab bug test' 任务使用MCP
"""
import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def create_crab_bug_task():
    """创建 'crab bug test' 任务"""
    server_params = StdioServerParameters(
        command="python",
        args=["/Users/xiejiawei/codeLearn/mcp/fastAPIMCP/task_manager_app/mcp_server_api.py"],
        env=None
    )
    
    print("🦀 创建 'crab bug test' 任务 via MCP")
    print("=" * 50)
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            print("✅ MCP session initialized")
            
            # 创建 crab bug test 任务
            result = await session.call_tool("create_task", {
                "title": "crab bug test",
                "description": "Testing crab-related bug fixes and functionality",
                "priority": "medium"
            })
            
            print("📋 Task created:")
            print(result.content[0].text)
            
            # 列出所有任务显示新任务
            print("\n📝 所有任务列表:")
            all_tasks = await session.call_tool("list_tasks", {})
            print(all_tasks.content[0].text)

if __name__ == "__main__":
    asyncio.run(create_crab_bug_task())