# Task Manager Web App with MCP Integration

A modern task management web application built with FastAPI that exposes its functionality through the Model Context Protocol (MCP), allowing AI assistants and other clients to interact with tasks programmatically.

## Features

### Web Interface
- ✅ Create, view, and manage tasks through a modern web UI
- ✅ Task status tracking (pending, in_progress, completed)
- ✅ Priority levels (low, medium, high)
- ✅ Real-time task updates
- ✅ Responsive design

### MCP Integration
- 🔌 FastAPI endpoints automatically exposed as MCP tools
- 🤖 Compatible with Claude Desktop and other MCP clients
- 🛠️ Six main tools available:
  - `list_tasks` - List and filter tasks
  - `create_task` - Create new tasks
  - `get_task` - Get specific task details
  - `update_task` - Update task properties
  - `delete_task` - Remove tasks
  - `update_task_status` - Quick status updates

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the web application:
```bash
python main.py
```

3. Access the web interface at: http://localhost:8000

## MCP Integration Setup

### Option 1: FastAPI-MCP (Recommended)
The main application automatically exposes MCP endpoints at `/mcp` when running.

**MCP Server URL**: `http://localhost:8000/mcp`

### Option 2: Standalone MCP Server
Install the standalone MCP server in Claude Desktop:

```bash
mcp install /path/to/task_manager_app/mcp_server.py --name task-manager
```

## API Endpoints

All API endpoints are available at `/api/` and automatically exposed as MCP tools:

- `GET /api/tasks` - List tasks with optional filtering
- `POST /api/tasks` - Create a new task
- `GET /api/tasks/{task_id}` - Get task by ID
- `PUT /api/tasks/{task_id}` - Update task
- `DELETE /api/tasks/{task_id}` - Delete task
- `PATCH /api/tasks/{task_id}/status` - Update task status

## Usage Examples

### Creating a Task via MCP
```json
{
  "tool": "create_task",
  "arguments": {
    "title": "Implement user authentication",
    "description": "Add JWT-based auth system",
    "priority": "high"
  }
}
```

### Updating Task Status via MCP
```json
{
  "tool": "update_task_status", 
  "arguments": {
    "task_id": "123",
    "status": "completed"
  }
}
```

### Listing Tasks via MCP
```json
{
  "tool": "list_tasks",
  "arguments": {
    "status": "in_progress",
    "priority": "high"
  }
}
```

## Demo

1. Start the application: `python main.py`
2. Open http://localhost:8000 in your browser
3. Create some tasks using the web interface
4. Use Claude Desktop or another MCP client to interact with tasks
5. See real-time synchronization between web and MCP interfaces

## Architecture

- **FastAPI**: Modern Python web framework
- **FastAPI-MCP**: Automatic MCP tool generation from API endpoints
- **Pydantic**: Data validation and serialization
- **Jinja2**: HTML templating
- **In-memory storage**: Simple task storage (replace with database in production)

## Next Steps

- [ ] Add database persistence (PostgreSQL/SQLite)
- [ ] Implement user authentication
- [ ] Add task assignments and collaboration
- [ ] Create mobile-responsive design
- [ ] Add task due dates and notifications
- [ ] Implement task search and filtering