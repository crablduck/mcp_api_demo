#!/usr/bin/env python3
"""
MCP Server for Task Manager
This script creates a standalone MCP server that can be used with Claude Desktop
"""

import asyncio
import json
from datetime import datetime
from typing import Any, Dict, List

from mcp.server import Server
from mcp.types import (
    Resource, 
    Tool, 
    TextContent, 
    ImageContent, 
    EmbeddedResource
)
import mcp.server.stdio
import mcp.types as types

# Task data structure (in production, this would connect to your API or database)
tasks_db = {
    "1": {
        "id": "1",
        "title": "Setup project repository",
        "description": "Initialize Git repository and setup initial project structure",
        "status": "completed",
        "priority": "high",
        "created_at": "2025-01-17T10:00:00",
        "updated_at": "2025-01-17T10:00:00"
    },
    "2": {
        "id": "2", 
        "title": "Implement user authentication",
        "description": "Add JWT-based authentication system",
        "status": "in_progress",
        "priority": "high",
        "created_at": "2025-01-17T11:00:00",
        "updated_at": "2025-01-17T11:00:00"
    },
    "3": {
        "id": "3",
        "title": "Write API documentation",
        "description": "Create comprehensive API documentation using OpenAPI",
        "status": "pending",
        "priority": "medium",
        "created_at": "2025-01-17T12:00:00",
        "updated_at": "2025-01-17T12:00:00"
    }
}

server = Server("task-manager")

@server.list_tools()
async def handle_list_tools() -> List[Tool]:
    """
    List available tools for task management.
    """
    return [
        Tool(
            name="list_tasks",
            description="List all tasks with optional filtering by status and priority",
            inputSchema={
                "type": "object",
                "properties": {
                    "status": {
                        "type": "string",
                        "enum": ["pending", "in_progress", "completed"],
                        "description": "Filter tasks by status"
                    },
                    "priority": {
                        "type": "string", 
                        "enum": ["low", "medium", "high"],
                        "description": "Filter tasks by priority"
                    }
                }
            }
        ),
        Tool(
            name="create_task",
            description="Create a new task",
            inputSchema={
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "Task title (required)"
                    },
                    "description": {
                        "type": "string",
                        "description": "Task description (optional)"
                    },
                    "priority": {
                        "type": "string",
                        "enum": ["low", "medium", "high"],
                        "description": "Task priority (default: medium)"
                    }
                },
                "required": ["title"]
            }
        ),
        Tool(
            name="get_task",
            description="Get a specific task by ID",
            inputSchema={
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "string",
                        "description": "Task ID"
                    }
                },
                "required": ["task_id"]
            }
        ),
        Tool(
            name="update_task",
            description="Update an existing task",
            inputSchema={
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "string",
                        "description": "Task ID"
                    },
                    "title": {
                        "type": "string",
                        "description": "New task title"
                    },
                    "description": {
                        "type": "string",
                        "description": "New task description"
                    },
                    "status": {
                        "type": "string",
                        "enum": ["pending", "in_progress", "completed"],
                        "description": "New task status"
                    },
                    "priority": {
                        "type": "string",
                        "enum": ["low", "medium", "high"],
                        "description": "New task priority"
                    }
                },
                "required": ["task_id"]
            }
        ),
        Tool(
            name="delete_task",
            description="Delete a task",
            inputSchema={
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "string",
                        "description": "Task ID to delete"
                    }
                },
                "required": ["task_id"]
            }
        ),
        Tool(
            name="update_task_status",
            description="Update only the status of a task",
            inputSchema={
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "string",
                        "description": "Task ID"
                    },
                    "status": {
                        "type": "string",
                        "enum": ["pending", "in_progress", "completed"],
                        "description": "New task status"
                    }
                },
                "required": ["task_id", "status"]
            }
        )
    ]

@server.call_tool()
async def handle_call_tool(name: str, arguments: Dict[str, Any]) -> List[types.TextContent]:
    """
    Handle tool calls for task management operations.
    """
    if name == "list_tasks":
        status_filter = arguments.get("status")
        priority_filter = arguments.get("priority")
        
        tasks = list(tasks_db.values())
        
        if status_filter:
            tasks = [task for task in tasks if task["status"] == status_filter]
        if priority_filter:
            tasks = [task for task in tasks if task["priority"] == priority_filter]
        
        # Sort by created_at descending
        tasks.sort(key=lambda x: x["created_at"], reverse=True)
        
        return [TextContent(type="text", text=json.dumps(tasks, indent=2))]
    
    elif name == "create_task":
        import uuid
        
        task_id = str(uuid.uuid4())
        now = datetime.now().isoformat()
        
        task = {
            "id": task_id,
            "title": arguments["title"],
            "description": arguments.get("description"),
            "status": "pending",
            "priority": arguments.get("priority", "medium"),
            "created_at": now,
            "updated_at": now
        }
        
        tasks_db[task_id] = task
        
        return [TextContent(type="text", text=f"Task created successfully:\n{json.dumps(task, indent=2)}")]
    
    elif name == "get_task":
        task_id = arguments["task_id"]
        
        if task_id not in tasks_db:
            return [TextContent(type="text", text=f"Error: Task with ID '{task_id}' not found")]
        
        task = tasks_db[task_id]
        return [TextContent(type="text", text=json.dumps(task, indent=2))]
    
    elif name == "update_task":
        task_id = arguments["task_id"]
        
        if task_id not in tasks_db:
            return [TextContent(type="text", text=f"Error: Task with ID '{task_id}' not found")]
        
        task = tasks_db[task_id]
        
        # Update fields if provided
        if "title" in arguments:
            task["title"] = arguments["title"]
        if "description" in arguments:
            task["description"] = arguments["description"]
        if "status" in arguments:
            task["status"] = arguments["status"]
        if "priority" in arguments:
            task["priority"] = arguments["priority"]
        
        task["updated_at"] = datetime.now().isoformat()
        tasks_db[task_id] = task
        
        return [TextContent(type="text", text=f"Task updated successfully:\n{json.dumps(task, indent=2)}")]
    
    elif name == "delete_task":
        task_id = arguments["task_id"]
        
        if task_id not in tasks_db:
            return [TextContent(type="text", text=f"Error: Task with ID '{task_id}' not found")]
        
        deleted_task = tasks_db.pop(task_id)
        
        return [TextContent(type="text", text=f"Task deleted successfully:\n{json.dumps(deleted_task, indent=2)}")]
    
    elif name == "update_task_status":
        task_id = arguments["task_id"]
        new_status = arguments["status"]
        
        if task_id not in tasks_db:
            return [TextContent(type="text", text=f"Error: Task with ID '{task_id}' not found")]
        
        task = tasks_db[task_id]
        task["status"] = new_status
        task["updated_at"] = datetime.now().isoformat()
        tasks_db[task_id] = task
        
        return [TextContent(type="text", text=f"Task status updated successfully:\n{json.dumps(task, indent=2)}")]
    
    else:
        return [TextContent(type="text", text=f"Unknown tool: {name}")]

async def main():
    # Run the server using stdin/stdout streams
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )

if __name__ == "__main__":
    asyncio.run(main())