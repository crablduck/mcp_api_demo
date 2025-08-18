# FastAPI-MCP 集成详细教程

## 概述

FastAPI-MCP 是一个强大的库，可以自动将 FastAPI 的 REST API 端点转换为 MCP (Model Context Protocol) 工具，让 AI 助手能够直接调用你的 API。这个教程将详细讲解如何实现这种转换。

## 核心概念

### 什么是 FastAPI-MCP？

FastAPI-MCP 通过以下机制工作：
1. **自动发现**: 扫描 FastAPI 应用中的所有路由
2. **工具生成**: 将每个带有 `operation_id` 的端点转换为 MCP 工具
3. **参数映射**: 自动将 HTTP 参数映射为 MCP 工具参数
4. **类型转换**: 使用 Pydantic 模型自动生成 JSON Schema

## 最简实现（3 步骤）

### 步骤 1: 安装依赖

```bash
pip install fastapi fastapi-mcp uvicorn
```

### 步骤 2: 创建基础 FastAPI 应用

```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI(title="My MCP App")

@app.get("/api/hello", operation_id="say_hello")
async def say_hello(name: str = "World"):
    """向指定的人问好"""
    return {"message": f"Hello, {name}!"}

# 核心代码：启用 MCP 集成
mcp = FastApiMCP(app)
mcp.mount_http()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

### 步骤 3: 运行和测试

```bash
python app.py
```

现在你的 API 已经可以被 MCP 客户端调用：
- REST API: `GET http://localhost:8000/api/hello?name=Alice`
- MCP 端点: `http://localhost:8000/mcp`
- MCP 工具: `say_hello`

## 核心机制深度解析

### 1. operation_id 的作用

`operation_id` 是将 FastAPI 端点转换为 MCP 工具的关键：

```python
# ❌ 没有 operation_id - 不会成为 MCP 工具
@app.get("/api/users")
async def get_users():
    return users

# ✅ 有 operation_id - 自动成为 MCP 工具 "list_users"
@app.get("/api/users", operation_id="list_users")
async def get_users():
    return users
```

### 2. 参数类型自动映射

FastAPI-MCP 会自动处理不同类型的参数：

```python
from typing import Optional
from enum import Enum

class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"  
    HIGH = "high"

@app.get("/api/tasks", operation_id="list_tasks")
async def list_tasks(
    # 查询参数 -> MCP 工具参数
    status: Optional[str] = None,           # 可选字符串
    priority: Optional[Priority] = None,    # 枚举类型
    limit: int = 10,                        # 带默认值的整数
    active_only: bool = True                # 布尔类型
):
    """列出任务"""
    # 实现逻辑...
    pass
```

MCP 客户端调用时：
```json
{
  "tool": "list_tasks",
  "arguments": {
    "status": "pending",
    "priority": "high",
    "limit": 5,
    "active_only": false
  }
}
```

### 3. 路径参数处理

```python
@app.get("/api/tasks/{task_id}", operation_id="get_task")
async def get_task(task_id: str):
    """获取特定任务"""
    return tasks.get(task_id)

@app.put("/api/tasks/{task_id}/status", operation_id="update_task_status")
async def update_task_status(task_id: str, status: str):
    """更新任务状态"""
    # task_id 来自路径，status 来自查询参数或请求体
    pass
```

### 4. 请求体自动处理

```python
from pydantic import BaseModel

class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    priority: Priority = Priority.MEDIUM

@app.post("/api/tasks", operation_id="create_task")
async def create_task(task_data: TaskCreate):
    """创建新任务"""
    # TaskCreate 模型会自动转换为 MCP 工具的参数结构
    return {"id": "123", **task_data.dict()}
```

MCP 客户端调用：
```json
{
  "tool": "create_task",
  "arguments": {
    "title": "完成项目文档",
    "description": "编写用户手册和API文档",
    "priority": "high"
  }
}
```

## 实际案例：完整的任务管理系统

```python
from fastapi import FastAPI, HTTPException
from fastapi_mcp import FastApiMCP
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from enum import Enum
import uuid

# 数据模型定义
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

# FastAPI 应用
app = FastAPI(title="Task Manager with MCP")

# 内存存储
tasks: dict[str, Task] = {}

# API 端点（自动转换为 MCP 工具）

@app.get("/api/tasks", response_model=List[Task], operation_id="list_tasks")
async def list_tasks(
    status: Optional[TaskStatus] = None,
    priority: Optional[TaskPriority] = None,
    limit: int = 100
):
    """
    列出任务，支持按状态和优先级过滤
    
    MCP 工具名: list_tasks
    参数: status, priority, limit
    """
    result = list(tasks.values())
    
    if status:
        result = [t for t in result if t.status == status]
    if priority:
        result = [t for t in result if t.priority == priority]
    
    # 按创建时间倒序排列，限制数量
    result = sorted(result, key=lambda x: x.created_at, reverse=True)[:limit]
    return result

@app.post("/api/tasks", response_model=Task, operation_id="create_task")
async def create_task(task_data: TaskCreate):
    """
    创建新任务
    
    MCP 工具名: create_task
    参数: title, description, priority
    """
    task_id = str(uuid.uuid4())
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
    """
    获取特定任务
    
    MCP 工具名: get_task
    参数: task_id
    """
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    return tasks[task_id]

@app.put("/api/tasks/{task_id}", response_model=Task, operation_id="update_task")
async def update_task(task_id: str, task_update: TaskUpdate):
    """
    更新任务
    
    MCP 工具名: update_task
    参数: task_id, title, description, status, priority
    """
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
    """
    删除任务
    
    MCP 工具名: delete_task
    参数: task_id
    """
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    
    del tasks[task_id]
    return {"message": "Task deleted successfully"}

@app.patch("/api/tasks/{task_id}/status", response_model=Task, operation_id="update_task_status")
async def update_task_status(task_id: str, status: TaskStatus):
    """
    快速更新任务状态
    
    MCP 工具名: update_task_status
    参数: task_id, status
    """
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task = tasks[task_id]
    task.status = status
    task.updated_at = datetime.now()
    return task

# 关键：启用 MCP 集成
mcp = FastApiMCP(app)
mcp.mount_http()

# 添加一些示例数据
if not tasks:
    sample_task = Task(
        id="sample-1",
        title="学习 FastAPI-MCP",
        description="深入理解 FastAPI 和 MCP 的集成机制",
        priority=TaskPriority.HIGH,
        status=TaskStatus.IN_PROGRESS,
        created_at=datetime.now(),
        updated_at=datetime.now()
    )
    tasks["sample-1"] = sample_task

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

## MCP 工具的工作流程

### 1. FastAPI-MCP 扫描过程

启动时，FastAPI-MCP 会：

```python
# 内部工作原理（简化版）
class FastApiMCP:
    def __init__(self, app: FastAPI):
        self.app = app
        self.tools = []
        self._scan_routes()
    
    def _scan_routes(self):
        for route in self.app.routes:
            if hasattr(route, 'operation_id') and route.operation_id:
                tool = self._create_mcp_tool(route)
                self.tools.append(tool)
    
    def _create_mcp_tool(self, route):
        # 从路由创建 MCP 工具定义
        return {
            "name": route.operation_id,
            "description": route.description or "",
            "inputSchema": self._generate_schema(route)
        }
```

### 2. 参数映射规则

| FastAPI 参数类型 | MCP 工具参数 | 示例 |
|------------------|--------------|------|
| 路径参数 | 必需参数 | `{task_id}` → `task_id: string` |
| 查询参数 | 可选参数 | `?status=pending` → `status?: string` |
| 请求体 | 对象参数 | `TaskCreate` → `{title, description, priority}` |
| 枚举类型 | 受限值 | `Priority.HIGH` → `enum: ["low", "medium", "high"]` |

### 3. 调用流程

```
MCP 客户端调用
       ↓
FastAPI-MCP 接收
       ↓
参数验证和转换
       ↓
内部 HTTP 请求
       ↓
FastAPI 路由处理
       ↓
返回结果给 MCP 客户端
```

## 高级配置

### 1. 自定义 MCP 挂载路径

```python
# 默认挂载在 /mcp
mcp.mount_http()

# 自定义路径
mcp.mount_http(path="/my-mcp")
```

### 2. 选择性暴露端点

```python
# 只有带 operation_id 的端点才会暴露为 MCP 工具

# ✅ 暴露为 MCP 工具
@app.get("/api/public-data", operation_id="get_public_data")
async def get_public_data():
    return {"data": "public"}

# ❌ 不暴露（没有 operation_id）
@app.get("/api/internal-status")
async def internal_status():
    return {"status": "internal"}
```

### 3. 工具描述优化

```python
@app.get("/api/tasks", operation_id="list_tasks")
async def list_tasks(
    status: Optional[TaskStatus] = None,
    priority: Optional[TaskPriority] = None
):
    """
    获取任务列表，支持状态和优先级过滤
    
    这个端点允许 MCP 客户端检索和过滤任务。
    状态可以是 pending、in_progress 或 completed。
    优先级可以是 low、medium 或 high。
    """
    # 实现...
```

### 4. 错误处理

```python
from fastapi import HTTPException

@app.get("/api/tasks/{task_id}", operation_id="get_task")
async def get_task(task_id: str):
    """获取特定任务"""
    if task_id not in tasks:
        # HTTPException 会自动转换为 MCP 错误响应
        raise HTTPException(
            status_code=404, 
            detail=f"Task with ID '{task_id}' not found"
        )
    return tasks[task_id]
```

## 实用技巧和最佳实践

### 1. 命名约定

```python
# ✅ 好的 operation_id 命名
@app.get("/api/users", operation_id="list_users")
@app.post("/api/users", operation_id="create_user")
@app.get("/api/users/{user_id}", operation_id="get_user")
@app.put("/api/users/{user_id}", operation_id="update_user")
@app.delete("/api/users/{user_id}", operation_id="delete_user")

# ❌ 避免的命名
@app.get("/api/users", operation_id="getUsersList")  # 驼峰命名
@app.post("/api/users", operation_id="new_user")      # 不一致的动词
```

### 2. 参数验证

```python
from pydantic import validator, Field

class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, description="任务标题")
    description: Optional[str] = Field(None, max_length=1000, description="任务描述")
    priority: TaskPriority = Field(TaskPriority.MEDIUM, description="任务优先级")
    
    @validator('title')
    def title_must_not_be_empty(cls, v):
        if not v.strip():
            raise ValueError('标题不能为空')
        return v.strip()
```

### 3. 响应模型优化

```python
from typing import Union

class SuccessResponse(BaseModel):
    success: bool = True
    message: str
    data: Optional[dict] = None

class ErrorResponse(BaseModel):
    success: bool = False
    error: str
    details: Optional[dict] = None

@app.delete("/api/tasks/{task_id}", 
           response_model=Union[SuccessResponse, ErrorResponse],
           operation_id="delete_task")
async def delete_task(task_id: str):
    """删除任务"""
    if task_id not in tasks:
        return ErrorResponse(error="Task not found")
    
    del tasks[task_id]
    return SuccessResponse(message="Task deleted successfully")
```

### 4. 文档字符串模板

```python
@app.post("/api/tasks", operation_id="create_task")
async def create_task(task_data: TaskCreate):
    """
    创建新任务
    
    Args:
        task_data: 任务创建数据，包含标题、描述和优先级
    
    Returns:
        Task: 创建的任务对象，包含生成的 ID 和时间戳
    
    Raises:
        400: 任务数据验证失败
        500: 服务器内部错误
    
    Example:
        创建一个高优先级的任务：
        {"title": "重要任务", "priority": "high"}
    """
    # 实现...
```

## 调试和测试

### 1. 查看生成的 MCP 工具

启动应用后，访问：
- Swagger UI: `http://localhost:8000/docs`
- MCP 工具列表: `http://localhost:8000/mcp/tools`

### 2. 测试 MCP 调用

```python
import requests

# 测试 MCP 工具调用
response = requests.post("http://localhost:8000/mcp/call", json={
    "tool": "create_task",
    "arguments": {
        "title": "测试任务",
        "description": "通过 MCP 创建的任务",
        "priority": "high"
    }
})

print(response.json())
```

### 3. 单元测试

```python
import pytest
from fastapi.testclient import TestClient

client = TestClient(app)

def test_mcp_create_task():
    """测试 MCP 创建任务功能"""
    response = client.post("/mcp/call", json={
        "tool": "create_task",
        "arguments": {
            "title": "测试任务",
            "priority": "high"
        }
    })
    
    assert response.status_code == 200
    result = response.json()
    assert result["title"] == "测试任务"
    assert result["priority"] == "high"
```

## 与 Claude Desktop 集成

### 1. Claude Desktop 配置

创建或编辑 `claude_desktop_config.json`：

```json
{
  "mcpServers": {
    "task-manager": {
      "command": "python",
      "args": ["-m", "fastapi_mcp.server", "main:app"],
      "cwd": "/path/to/your/project",
      "env": {
        "PYTHONPATH": "/path/to/your/project"
      }
    }
  }
}
```

### 2. 启动脚本

创建 `start_mcp.py`：

```python
#!/usr/bin/env python3
import uvicorn
from main import app

if __name__ == "__main__":
    # 生产环境配置
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=8000,
        log_level="info"
    )
```

## 常见问题和解决方案

### 1. 端点未暴露为 MCP 工具

**问题**: API 端点存在但 MCP 工具列表中没有

**解决**: 检查是否设置了 `operation_id`

```python
# ❌ 缺少 operation_id
@app.get("/api/tasks")
async def list_tasks():
    pass

# ✅ 正确设置
@app.get("/api/tasks", operation_id="list_tasks")
async def list_tasks():
    pass
```

### 2. 参数类型错误

**问题**: MCP 调用时参数类型不匹配

**解决**: 确保 Pydantic 模型类型正确

```python
# ❌ 类型不明确
@app.get("/api/tasks", operation_id="list_tasks")
async def list_tasks(limit):  # 没有类型注解
    pass

# ✅ 明确的类型
@app.get("/api/tasks", operation_id="list_tasks")
async def list_tasks(limit: int = 10):
    pass
```

### 3. 复杂对象参数

**问题**: 复杂嵌套对象无法正确转换

**解决**: 使用扁平化的模型结构

```python
# ❌ 过度嵌套
class ComplexTask(BaseModel):
    info: dict
    metadata: dict
    relations: list

# ✅ 扁平化
class Task(BaseModel):
    title: str
    description: str
    tags: List[str]
    assignee_id: Optional[str] = None
```

## 总结

FastAPI-MCP 通过简单的几行代码，就能将你的 REST API 转换为 MCP 工具：

1. **安装**: `pip install fastapi-mcp`
2. **导入**: `from fastapi_mcp import FastApiMCP`
3. **设置**: 为端点添加 `operation_id`
4. **启用**: `mcp = FastApiMCP(app); mcp.mount_http()`

关键要点：
- `operation_id` 决定了哪些端点会成为 MCP 工具
- Pydantic 模型自动转换为 JSON Schema
- 支持路径参数、查询参数和请求体
- 错误处理自动映射到 MCP 错误响应
- 零配置启动，但支持高级自定义

这种方式让你可以同时拥有传统的 REST API 和现代的 MCP 集成，为 AI 助手提供强大的程序化访问能力。