"""
Task Manager Web App with FastAPI and MCP integration
"""
from fastapi import FastAPI, HTTPException, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from enum import Enum
import uuid

from fastapi_mcp import FastApiMCP

# Initialize FastAPI app
app = FastAPI(title="Task Manager", description="A task management system with MCP integration")

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Task models
class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"

class TaskPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class Task(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    status: TaskStatus = TaskStatus.PENDING
    priority: TaskPriority = TaskPriority.MEDIUM
    created_at: datetime
    updated_at: datetime
    due_date: Optional[datetime] = None

class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    priority: TaskPriority = TaskPriority.MEDIUM
    due_date: Optional[datetime] = None

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    due_date: Optional[datetime] = None

# In-memory storage (replace with database in production)
tasks_db: dict[str, Task] = {}

# Web Routes
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Home page showing all tasks"""
    return templates.TemplateResponse("index.html", {"request": request, "tasks": list(tasks_db.values())})

@app.post("/tasks/create", response_class=HTMLResponse)
async def create_task_form(
    request: Request,
    title: str = Form(...),
    description: str = Form(""),
    priority: str = Form("medium")
):
    """Create a new task from web form"""
    task_id = str(uuid.uuid4())
    now = datetime.now()
    
    task = Task(
        id=task_id,
        title=title,
        description=description if description else None,
        priority=TaskPriority(priority),
        created_at=now,
        updated_at=now
    )
    
    tasks_db[task_id] = task
    return templates.TemplateResponse("index.html", {"request": request, "tasks": list(tasks_db.values())})

# API Routes (exposed as MCP tools)
@app.get("/api/tasks", response_model=List[Task], tags=["tasks"], operation_id="list_tasks")
async def list_tasks(
    status: Optional[TaskStatus] = None,
    priority: Optional[TaskPriority] = None
):
    """
    List all tasks with optional filtering by status and priority.
    
    This endpoint can be used by MCP clients to retrieve tasks.
    """
    tasks = list(tasks_db.values())
    
    if status:
        tasks = [task for task in tasks if task.status == status]
    if priority:
        tasks = [task for task in tasks if task.priority == priority]
    
    return sorted(tasks, key=lambda x: x.created_at, reverse=True)

@app.post("/api/tasks", response_model=Task, tags=["tasks"], operation_id="create_task")
async def create_task(task_data: TaskCreate):
    """
    Create a new task.
    
    This endpoint can be used by MCP clients to create new tasks.
    """
    task_id = str(uuid.uuid4())
    now = datetime.now()
    
    task = Task(
        id=task_id,
        title=task_data.title,
        description=task_data.description,
        priority=task_data.priority,
        created_at=now,
        updated_at=now,
        due_date=task_data.due_date
    )
    
    tasks_db[task_id] = task
    return task

@app.get("/api/tasks/{task_id}", response_model=Task, tags=["tasks"], operation_id="get_task")
async def get_task(task_id: str):
    """
    Get a specific task by ID.
    
    This endpoint can be used by MCP clients to retrieve task details.
    """
    if task_id not in tasks_db:
        raise HTTPException(status_code=404, detail="Task not found")
    return tasks_db[task_id]

@app.put("/api/tasks/{task_id}", response_model=Task, tags=["tasks"], operation_id="update_task")
async def update_task(task_id: str, task_update: TaskUpdate):
    """
    Update an existing task.
    
    This endpoint can be used by MCP clients to modify task properties.
    """
    if task_id not in tasks_db:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task = tasks_db[task_id]
    update_data = task_update.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(task, field, value)
    
    task.updated_at = datetime.now()
    tasks_db[task_id] = task
    return task

@app.delete("/api/tasks/{task_id}", tags=["tasks"], operation_id="delete_task")
async def delete_task(task_id: str):
    """
    Delete a task.
    
    This endpoint can be used by MCP clients to remove tasks.
    """
    if task_id not in tasks_db:
        raise HTTPException(status_code=404, detail="Task not found")
    
    del tasks_db[task_id]
    return {"message": "Task deleted successfully"}

@app.patch("/api/tasks/{task_id}/status", response_model=Task, tags=["tasks"], operation_id="update_task_status")
async def update_task_status(task_id: str, status: TaskStatus):
    """
    Update only the status of a task.
    
    This endpoint can be used by MCP clients to change task status quickly.
    """
    if task_id not in tasks_db:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task = tasks_db[task_id]
    task.status = status
    task.updated_at = datetime.now()
    tasks_db[task_id] = task
    return task

# Initialize MCP integration
mcp = FastApiMCP(app)

# Mount the MCP server to expose API endpoints as MCP tools
mcp.mount_http()

# Add some sample tasks for demonstration
sample_tasks = [
    Task(
        id="1",
        title="Setup project repository",
        description="Initialize Git repository and setup initial project structure",
        status=TaskStatus.COMPLETED,
        priority=TaskPriority.HIGH,
        created_at=datetime.now(),
        updated_at=datetime.now()
    ),
    Task(
        id="2", 
        title="Implement user authentication",
        description="Add JWT-based authentication system",
        status=TaskStatus.IN_PROGRESS,
        priority=TaskPriority.HIGH,
        created_at=datetime.now(),
        updated_at=datetime.now()
    ),
    Task(
        id="3",
        title="Write API documentation",
        description="Create comprehensive API documentation using OpenAPI",
        status=TaskStatus.PENDING,
        priority=TaskPriority.MEDIUM,
        created_at=datetime.now(),
        updated_at=datetime.now()
    )
]

for task in sample_tasks:
    tasks_db[task.id] = task

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)