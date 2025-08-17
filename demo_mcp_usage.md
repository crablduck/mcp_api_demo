# 🎯 MCP Task Manager Usage Demo

## Configuration Complete! ✅

Your MCP server has been successfully installed and configured. Here's how to use it:

## 🚀 Quick Start

### Method 1: Using Claude Desktop (Recommended)

1. **Restart Claude Desktop** to load the new MCP server
2. **Test the connection** by typing natural language commands

#### Example Commands You Can Use:

```
📝 "List all my tasks"
➕ "Create a new task called 'Review code' with high priority"
🔄 "Mark task 123 as completed"
🔍 "Show me all high priority tasks"
📊 "Get details for task abc-def-123"
✏️ "Update the description of task 456 to 'Updated description'"
🗑️ "Delete task 789"
```

### Method 2: Direct MCP Tool Calls

If you want to use specific MCP tools directly:

#### list_tasks
```
Use the list_tasks tool to show all tasks with status "pending"
```

#### create_task  
```
Use the create_task tool with:
- title: "Implement user authentication"
- description: "Add JWT-based auth system"
- priority: "high"
```

#### update_task_status
```
Use the update_task_status tool to change task "abc-123" to "completed"
```

## 🛠️ Available MCP Tools

| Tool Name | Purpose | Example Usage |
|-----------|---------|---------------|
| `list_tasks` | List/filter tasks | "Show pending tasks" |
| `create_task` | Create new task | "Create a task to fix bugs" |
| `get_task` | Get task details | "Get details of task 123" |
| `update_task` | Update task properties | "Update task title" |
| `delete_task` | Remove task | "Delete task 456" |
| `update_task_status` | Change status only | "Mark as completed" |

## 🎮 Interactive Testing

You can test the MCP server interactively:

```bash
# Run the interactive MCP client
python mcp_client_examples.py interactive

# Or run automated examples
python mcp_client_examples.py
```

## 🌐 Web Interface + MCP Integration

1. **Start the web app**: `python main.py` (runs on port 8001)
2. **Access web UI**: http://localhost:8001
3. **Use MCP tools**: Through Claude Desktop or other MCP clients
4. **See real-time sync**: Changes made via MCP appear in web UI and vice versa

## 📋 Example Conversation Flow

**You**: "I need to manage my development tasks. Can you help me create a few tasks?"

**Claude**: I'll help you create and manage your development tasks using the task manager system.

**You**: "Create a task to implement user authentication with high priority"

**Claude**: ✅ I've created a new task for you:
- **Title**: Implement user authentication  
- **Priority**: High
- **Status**: Pending
- **ID**: abc-def-123

**You**: "Show me all my high priority tasks"

**Claude**: Here are your high priority tasks:
1. **Implement user authentication** (Pending) - ID: abc-def-123
2. **Setup CI/CD pipeline** (In Progress) - ID: def-456-789

**You**: "Mark the authentication task as in progress"

**Claude**: ✅ Task "Implement user authentication" has been updated to "In Progress"

**You**: "Create another task to write unit tests with medium priority"

**Claude**: ✅ Created new task:
- **Title**: Write unit tests
- **Priority**: Medium  
- **Status**: Pending
- **ID**: ghi-789-101

## 🔧 Troubleshooting

### MCP Server Not Connecting?
```bash
# Check if MCP server runs standalone
python mcp_server.py

# Verify Claude Desktop config
cat ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

### Want to Reset?
```bash
# Re-run the installation
./install_mcp.sh

# Restart Claude Desktop
```

### Check Server Status
```bash
# Test MCP server directly
python mcp_client_examples.py
```

## 🎉 You're Ready!

Your task manager is now fully integrated with MCP! You can:

✅ **Create tasks** through natural conversation  
✅ **Track progress** with status updates  
✅ **Filter and search** tasks by priority/status  
✅ **Sync in real-time** between web UI and MCP  
✅ **Use any MCP client** (Claude Desktop, custom clients, etc.)

**Next Steps**: Start using it! Try creating a few tasks and managing them through Claude Desktop.