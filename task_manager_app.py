#!/usr/bin/env python3
"""
精简版任务管理MCP应用 - SSE 版本
专门用于 mcp-proxy 配置，同时包含Web界面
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

# 数据模型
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

class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    priority: TaskPriority = TaskPriority.MEDIUM

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None

# FastAPI应用
app = FastAPI(title="Minimal Task Manager MCP - SSE")

# 挂载静态文件和模板
try:
    app.mount("/static", StaticFiles(directory="static"), name="static")
except RuntimeError:
    pass  # static 目录可能不存在
templates = Jinja2Templates(directory="templates")

# 内存存储
tasks: dict[str, Task] = {}

# 添加一些示例数据
sample_tasks = [
    Task(
        id="demo1",
        title="学习 MCP 协议",
        description="了解 Model Context Protocol 的基本概念",
        status=TaskStatus.IN_PROGRESS,
        created_at=datetime.now(),
        updated_at=datetime.now()
    ),
    Task(
        id="demo2",
        title="配置 Cursor MCP",
        description="在 Cursor 中配置任务管理器 MCP 服务",
        status=TaskStatus.PENDING,
        created_at=datetime.now(),
        updated_at=datetime.now()
    )
]

for task in sample_tasks:
    tasks[task.id] = task

# Web 路由
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """首页显示所有任务"""
    return templates.TemplateResponse("index.html", {
        "request": request, 
        "tasks": list(tasks.values())
    })

@app.post("/tasks/create", response_class=HTMLResponse)
async def create_task_form(
    request: Request,
    title: str = Form(...),
    description: str = Form(""),
    priority: str = Form("medium")
):
    """从Web表单创建任务"""
    task_id = str(uuid.uuid4())[:8]
    now = datetime.now()
    
    task = Task(
        id=task_id,
        title=title,
        description=description if description else None,
        priority=TaskPriority(priority),
        created_at=now,
        updated_at=now
    )
    
    tasks[task_id] = task
    return templates.TemplateResponse("index.html", {
        "request": request, 
        "tasks": list(tasks.values())
    })

# API端点 (自动暴露为MCP工具)
@app.get("/api/tasks", response_model=List[Task], operation_id="list_tasks")
async def list_tasks(
    status: Optional[TaskStatus] = None,
    priority: Optional[TaskPriority] = None
):
    """列出任务"""
    result = list(tasks.values())
    if status:
        result = [t for t in result if t.status == status]
    if priority:
        result = [t for t in result if t.priority == priority]
    return sorted(result, key=lambda x: x.created_at, reverse=True)

@app.post("/api/tasks", response_model=Task, operation_id="create_task")
async def create_task(task_data: TaskCreate):
    """创建任务"""
    task_id = str(uuid.uuid4())[:8]  # 使用短ID便于查看
    now = datetime.now()
    
    task = Task(
        id=task_id,
        title=task_data.title,
        description=task_data.description,
        priority=task_data.priority,
        created_at=now,
        updated_at=now
    )
    
    tasks[task_id] = task
    return task

@app.get("/api/tasks/{task_id}", response_model=Task, operation_id="get_task")
async def get_task(task_id: str):
    """获取单个任务"""
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    return tasks[task_id]

@app.put("/api/tasks/{task_id}", response_model=Task, operation_id="update_task")
async def update_task(task_id: str, task_update: TaskUpdate):
    """更新任务"""
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task = tasks[task_id]
    update_data = task_update.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(task, field, value)
    
    task.updated_at = datetime.now()
    return task

@app.delete("/api/tasks/{task_id}", operation_id="delete_task")
async def delete_task(task_id: str):
    """删除任务"""
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    
    del tasks[task_id]
    return {"message": "Task deleted"}

# MCP集成 - SSE 版本
mcp = FastApiMCP(app)
mcp.mount_sse(mount_path="/mcp")  # 挂载到 /mcp 而不是默认的 /sse

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)