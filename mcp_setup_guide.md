# MCP Client Configuration Guide

This guide shows you how to configure different MCP clients to connect to your Task Manager system.

## Method 1: Claude Desktop Configuration (Recommended)

### Step 1: Locate Claude Desktop Config File

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
**Windows**: `%APPDATA%/Claude/claude_desktop_config.json`
**Linux**: `~/.config/Claude/claude_desktop_config.json`

### Step 2: Add Task Manager MCP Server

Add this configuration to your Claude Desktop config file:

```json
{
  "mcpServers": {
    "task-manager": {
      "command": "python",
      "args": ["/Users/xiejiawei/codeLearn/mcp/fastAPIMCP/task_manager_app/mcp_server.py"],
      "env": {
        "PYTHONPATH": "/Users/xiejiawei/codeLearn/mcp/fastAPIMCP/task_manager_app"
      }
    }
  }
}
```

**Note**: Replace the path with your actual path to the mcp_server.py file.

### Step 3: Restart Claude Desktop

After saving the config file, restart Claude Desktop to load the new MCP server.

## Method 2: FastAPI-MCP HTTP Server (Alternative)

If you prefer to use the HTTP-based MCP server:

```json
{
  "mcpServers": {
    "task-manager-http": {
      "command": "uvicorn",
      "args": ["main:app", "--host", "0.0.0.0", "--port", "8001"],
      "cwd": "/Users/xiejiawei/codeLearn/mcp/fastAPIMCP/task_manager_app",
      "env": {
        "PYTHONPATH": "/Users/xiejiawei/codeLearn/mcp/fastAPIMCP/task_manager_app"
      }
    }
  }
}
```

## Method 3: Using MCP CLI Tool

You can also install the MCP server using the Claude Code MCP CLI:

```bash
# Navigate to your task manager directory
cd /Users/xiejiawei/codeLearn/mcp/fastAPIMCP/task_manager_app

# Install the MCP server
mcp install mcp_server.py --name task-manager
```

## Method 4: Manual Installation via Claude Desktop Settings

1. Open Claude Desktop
2. Go to Settings → Developer
3. Add a new MCP server with:
   - **Name**: task-manager
   - **Command**: `python`
   - **Args**: `["/path/to/your/mcp_server.py"]`
   - **Working Directory**: `/path/to/your/task_manager_app`

## Testing Your MCP Connection

Once configured, you should be able to use these commands in Claude Desktop:

### 1. List all tasks
```
Please list all my tasks
```

### 2. Create a new task
```
Create a new task called "Review code changes" with high priority
```

### 3. Update task status
```
Mark task with ID "123" as completed
```

### 4. Filter tasks
```
Show me all high priority tasks that are in progress
```

## Available MCP Tools

Your task manager exposes these MCP tools:

1. **list_tasks** - List and filter tasks by status/priority
2. **create_task** - Create new tasks with title, description, priority
3. **get_task** - Get details of a specific task by ID
4. **update_task** - Update any properties of an existing task
5. **delete_task** - Remove a task completely
6. **update_task_status** - Quick status change (pending/in_progress/completed)

## Troubleshooting

### Issue: MCP server not connecting
**Solution**: 
- Check file paths in the config
- Ensure Python is in your PATH
- Verify the mcp_server.py file is executable: `chmod +x mcp_server.py`

### Issue: Permission denied
**Solution**:
```bash
chmod +x /path/to/your/mcp_server.py
```

### Issue: Module not found
**Solution**: Make sure all dependencies are installed:
```bash
pip install fastapi fastapi-mcp uvicorn pydantic
```

### Issue: Port already in use (for HTTP method)
**Solution**: Change the port in the configuration or kill the process using port 8001.

## Example Usage Session

Once configured, you can have conversations like this in Claude Desktop:

**You**: "Create a task to implement user authentication with high priority"

**Claude**: I'll create that task for you.
*[Uses create_task MCP tool]*
Task created successfully with ID: abc-123

**You**: "Show me all high priority tasks"

**Claude**: Here are your high priority tasks:
*[Uses list_tasks MCP tool with priority filter]*
- Task 1: Implement user authentication (Status: pending)
- Task 2: Setup CI/CD pipeline (Status: in_progress)

**You**: "Mark the authentication task as in progress"

**Claude**: I'll update that task status for you.
*[Uses update_task_status MCP tool]*
Task "Implement user authentication" is now marked as in progress.

This creates a seamless integration where you can manage your tasks through natural conversation with Claude!