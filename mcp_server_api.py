#!/usr/bin/env python3
"""
MCP Server for Task Manager (API-Connected Version)
This script creates an MCP server that connects to the Task Manager web API
ensuring data synchronization between MCP and web interface
"""

import asyncio
import json
import httpx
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

# API Configuration
API_BASE_URL = "http://localhost:8001/api"

# HTTP client for API calls
client = httpx.AsyncClient()

server = Server("task-manager-api")

async def api_call(method: str, endpoint: str, data: dict = None) -> dict:
    """Make API calls to the Task Manager web application"""
    url = f"{API_BASE_URL}{endpoint}"
    
    try:
        if method.upper() == "GET":
            response = await client.get(url)
        elif method.upper() == "POST":
            response = await client.post(url, json=data)
        elif method.upper() == "PUT":
            response = await client.put(url, json=data)
        elif method.upper() == "DELETE":
            response = await client.delete(url)
        elif method.upper() == "PATCH":
            response = await client.patch(url, json=data)
        else:
            raise ValueError(f"Unsupported HTTP method: {method}")
        
        response.raise_for_status()
        
        if response.status_code == 204:  # No content
            return {"message": "Success"}
        
        return response.json()
    
    except httpx.RequestError as e:
        return {"error": f"Request failed: {str(e)}"}
    except httpx.HTTPStatusError as e:
        return {"error": f"HTTP error {e.response.status_code}: {e.response.text}"}
    except Exception as e:
        return {"error": f"Unexpected error: {str(e)}"}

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
    Handle tool calls for task management operations by calling the web API.
    """
    if name == "list_tasks":
        # Build query parameters
        params = {}
        if "status" in arguments:
            params["status"] = arguments["status"]
        if "priority" in arguments:
            params["priority"] = arguments["priority"]
        
        # Build query string
        query_string = "&".join([f"{k}={v}" for k, v in params.items()])
        endpoint = "/tasks" + ("?" + query_string if query_string else "")
        
        result = await api_call("GET", endpoint)
        
        if "error" in result:
            return [TextContent(type="text", text=f"Error: {result['error']}")]
        
        return [TextContent(type="text", text=json.dumps(result, indent=2))]
    
    elif name == "create_task":
        task_data = {
            "title": arguments["title"],
            "priority": arguments.get("priority", "medium")
        }
        
        if "description" in arguments:
            task_data["description"] = arguments["description"]
        
        result = await api_call("POST", "/tasks", task_data)
        
        if "error" in result:
            return [TextContent(type="text", text=f"Error: {result['error']}")]
        
        return [TextContent(type="text", text=f"Task created successfully:\n{json.dumps(result, indent=2)}")]
    
    elif name == "get_task":
        task_id = arguments["task_id"]
        result = await api_call("GET", f"/tasks/{task_id}")
        
        if "error" in result:
            return [TextContent(type="text", text=f"Error: {result['error']}")]
        
        return [TextContent(type="text", text=json.dumps(result, indent=2))]
    
    elif name == "update_task":
        task_id = arguments["task_id"]
        
        # Build update data from provided arguments
        update_data = {}
        for field in ["title", "description", "status", "priority"]:
            if field in arguments:
                update_data[field] = arguments[field]
        
        result = await api_call("PUT", f"/tasks/{task_id}", update_data)
        
        if "error" in result:
            return [TextContent(type="text", text=f"Error: {result['error']}")]
        
        return [TextContent(type="text", text=f"Task updated successfully:\n{json.dumps(result, indent=2)}")]
    
    elif name == "delete_task":
        task_id = arguments["task_id"]
        result = await api_call("DELETE", f"/tasks/{task_id}")
        
        if "error" in result:
            return [TextContent(type="text", text=f"Error: {result['error']}")]
        
        return [TextContent(type="text", text=f"Task deleted successfully")]
    
    elif name == "update_task_status":
        task_id = arguments["task_id"]
        new_status = arguments["status"]
        
        result = await api_call("PATCH", f"/tasks/{task_id}/status", {"status": new_status})
        
        if "error" in result:
            return [TextContent(type="text", text=f"Error: {result['error']}")]
        
        return [TextContent(type="text", text=f"Task status updated successfully:\n{json.dumps(result, indent=2)}")]
    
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