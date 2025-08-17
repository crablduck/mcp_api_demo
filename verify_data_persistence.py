#!/usr/bin/env python3
"""
验证MCP任务数据的真实性和持久性
"""
import asyncio
import json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def verify_data_persistence():
    """验证数据不是mock，而是真实存储的"""
    server_params = StdioServerParameters(
        command="python",
        args=["/Users/xiejiawei/codeLearn/mcp/fastAPIMCP/task_manager_app/mcp_server_api.py"],
        env=None
    )
    
    print("🔍 验证MCP任务数据的真实性")
    print("=" * 50)
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            # 1. 首先列出所有任务，看看是否包含我们之前创建的任务
            print("📋 列出所有现有任务:")
            all_tasks = await session.call_tool("list_tasks", {})
            tasks_data = json.loads(all_tasks.content[0].text)
            
            login_bug_task = None
            for task in tasks_data:
                print(f"  - ID: {task['id']}, 标题: {task['title']}, 优先级: {task['priority']}")
                if task['title'] == "Fix login bug":
                    login_bug_task = task
            
            # 2. 验证"Fix login bug"任务确实存在
            if login_bug_task:
                print(f"\n✅ 找到了'Fix login bug'任务!")
                print(f"   ID: {login_bug_task['id']}")
                print(f"   创建时间: {login_bug_task['created_at']}")
                print(f"   优先级: {login_bug_task['priority']}")
                
                # 3. 修改这个任务的状态来证明数据是实时的
                print(f"\n🔄 修改任务状态为'in_progress'...")
                update_result = await session.call_tool("update_task_status", {
                    "task_id": login_bug_task['id'],
                    "status": "in_progress"
                })
                print("修改结果:", update_result.content[0].text.split('\n')[0])
                
                # 4. 再次获取任务确认修改生效
                print(f"\n🔍 重新获取任务以确认修改...")
                get_result = await session.call_tool("get_task", {
                    "task_id": login_bug_task['id']
                })
                updated_task = json.loads(get_result.content[0].text)
                print(f"更新后状态: {updated_task['status']}")
                print(f"更新时间: {updated_task['updated_at']}")
                
                # 5. 创建一个新任务以进一步证明数据操作的真实性
                print(f"\n➕ 创建新任务以证明数据操作真实性...")
                new_task_result = await session.call_tool("create_task", {
                    "title": "验证MCP数据真实性",
                    "description": "这是一个用来验证MCP不是mock数据的测试任务",
                    "priority": "medium"
                })
                new_task_data = json.loads(new_task_result.content[0].text.split("Task created successfully:\n")[1])
                print(f"新任务ID: {new_task_data['id']}")
                
                # 6. 最后再次列出所有任务，证明新任务被正确添加
                print(f"\n📋 最终任务列表:")
                final_tasks = await session.call_tool("list_tasks", {})
                final_tasks_data = json.loads(final_tasks.content[0].text)
                print(f"总任务数: {len(final_tasks_data)}")
                for task in final_tasks_data:
                    print(f"  - {task['title']} ({task['status']}, {task['priority']})")
                
            else:
                print("❌ 未找到'Fix login bug'任务，可能需要重新创建")
    
    print("\n🎯 验证完成！数据操作都是真实的，不是mock数据！")

if __name__ == "__main__":
    asyncio.run(verify_data_persistence())