# Task Manager with FastAPI and MCP Integration - 完整教程

## 项目概述

这是一个基于 FastAPI 构建的现代任务管理 Web 应用程序，集成了 Model Context Protocol (MCP)，允许 AI 助手和其他客户端以编程方式与任务进行交互。

### 核心特性

- **Web 界面**: 现代化的任务管理 UI，支持创建、查看和管理任务
- **任务状态跟踪**: pending（待处理）、in_progress（进行中）、completed（已完成）
- **优先级系统**: low（低）、medium（中）、high（高）
- **MCP 集成**: FastAPI 端点自动暴露为 MCP 工具
- **实时更新**: Web 界面和 MCP 接口之间的实时同步

## 项目结构

```
task_manager_app/
├── main.py                    # 主应用程序文件 (FastAPI + MCP)
├── mcp_server.py             # 独立 MCP 服务器
├── requirements.txt          # Python 依赖项
├── templates/
│   └── index.html           # Web 界面模板
├── static/                  # 静态文件目录 (空)
└── 其他辅助文件...
```

## 安装和运行

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

**依赖项说明:**
- `fastapi>=0.104.0` - 现代 Python Web 框架
- `fastapi-mcp>=0.1.0` - FastAPI 的 MCP 集成
- `uvicorn[standard]>=0.24.0` - ASGI 服务器
- `pydantic>=2.0.0` - 数据验证和序列化
- `jinja2>=3.1.2` - HTML 模板引擎
- `python-multipart>=0.0.6` - 处理表单数据

### 2. 启动应用

```bash
python main.py
```

应用将在 `http://localhost:8001` 启动。

### 3. 访问界面

- **Web 界面**: http://localhost:8001
- **API 文档**: http://localhost:8001/docs (Swagger UI)
- **MCP 端点**: http://localhost:8001/mcp

## 数据模型详解

### 任务模型 (Task)

```python
class Task(BaseModel):
    id: str                           # 唯一标识符
    title: str                        # 任务标题
    description: Optional[str] = None # 任务描述（可选）
    status: TaskStatus = PENDING      # 任务状态
    priority: TaskPriority = MEDIUM   # 优先级
    created_at: datetime             # 创建时间
    updated_at: datetime             # 更新时间
    due_date: Optional[datetime] = None # 截止日期（可选）
```

### 状态枚举

```python
class TaskStatus(str, Enum):
    PENDING = "pending"        # 待处理
    IN_PROGRESS = "in_progress" # 进行中
    COMPLETED = "completed"    # 已完成
```

### 优先级枚举

```python
class TaskPriority(str, Enum):
    LOW = "low"       # 低优先级
    MEDIUM = "medium" # 中优先级
    HIGH = "high"     # 高优先级
```

## API 端点详解

### 1. 列出任务
```http
GET /api/tasks?status=pending&priority=high
```
- **功能**: 获取任务列表，支持状态和优先级过滤
- **参数**: 
  - `status` (可选): 按状态过滤
  - `priority` (可选): 按优先级过滤
- **返回**: 任务数组，按创建时间降序排列

### 2. 创建任务
```http
POST /api/tasks
Content-Type: application/json

{
  "title": "实现用户认证",
  "description": "添加基于 JWT 的认证系统",
  "priority": "high"
}
```

### 3. 获取特定任务
```http
GET /api/tasks/{task_id}
```

### 4. 更新任务
```http
PUT /api/tasks/{task_id}
Content-Type: application/json

{
  "title": "新标题",
  "status": "in_progress"
}
```

### 5. 删除任务
```http
DELETE /api/tasks/{task_id}
```

### 6. 快速更新状态
```http
PATCH /api/tasks/{task_id}/status
Content-Type: application/json

{
  "status": "completed"
}
```

## MCP 集成详解

### MCP 是什么？

Model Context Protocol (MCP) 是一个协议，允许 AI 助手和其他客户端与应用程序进行标准化交互。

### 可用的 MCP 工具

1. **list_tasks** - 列出和过滤任务
2. **create_task** - 创建新任务
3. **get_task** - 获取特定任务详情
4. **update_task** - 更新任务属性
5. **delete_task** - 删除任务
6. **update_task_status** - 快速状态更新

### MCP 使用示例

#### 创建任务
```json
{
  "tool": "create_task",
  "arguments": {
    "title": "实现用户认证",
    "description": "添加 JWT 认证系统",
    "priority": "high"
  }
}
```

#### 更新任务状态
```json
{
  "tool": "update_task_status",
  "arguments": {
    "task_id": "123",
    "status": "completed"
  }
}
```

#### 过滤任务
```json
{
  "tool": "list_tasks",
  "arguments": {
    "status": "in_progress",
    "priority": "high"
  }
}
```

## 代码架构分析

### 主应用程序 (main.py)

#### 1. 应用初始化
```python
app = FastAPI(title="Task Manager", description="A task management system with MCP integration")

# 静态文件和模板
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")
```

#### 2. 数据存储
```python
# 内存存储（生产环境应使用数据库）
tasks_db: dict[str, Task] = {}
```

#### 3. Web 路由
- `GET /` - 主页，显示所有任务
- `POST /tasks/create` - 从 Web 表单创建任务

#### 4. API 路由
所有 `/api/` 端点都自动暴露为 MCP 工具，使用 `operation_id` 作为工具名称。

#### 5. MCP 集成
```python
mcp = FastApiMCP(app)
mcp.mount_http()  # 挂载 MCP 服务器
```

### 独立 MCP 服务器 (mcp_server.py)

提供独立的 MCP 服务器实现，可以与 Claude Desktop 等客户端集成。

#### 工具定义
每个工具都有详细的 JSON Schema 定义：

```python
Tool(
    name="create_task",
    description="Create a new task",
    inputSchema={
        "type": "object",
        "properties": {
            "title": {"type": "string", "description": "Task title (required)"},
            "description": {"type": "string", "description": "Task description (optional)"},
            "priority": {"type": "string", "enum": ["low", "medium", "high"]}
        },
        "required": ["title"]
    }
)
```

## Web 界面设计

### 响应式设计
- 现代化的 CSS 样式
- 渐变背景和阴影效果
- 悬停动画
- 移动设备友好

### 组件说明
1. **头部区域**: 应用标题和描述
2. **MCP 信息面板**: 显示 MCP 集成状态和端点
3. **创建任务表单**: 简洁的任务创建界面
4. **任务列表**: 卡片式任务显示，包含状态和优先级标签

### 状态和优先级样式
- **状态标签**: 不同颜色表示不同状态
  - 待处理: 黄色
  - 进行中: 蓝色
  - 已完成: 绿色
- **优先级标签**: 视觉区分优先级
  - 低: 灰色
  - 中: 黄色
  - 高: 红色

## 最佳实践和扩展建议

### 1. 数据持久化
当前使用内存存储，生产环境建议：
```python
# 使用 SQLAlchemy + PostgreSQL
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

DATABASE_URL = "postgresql://user:password@localhost/taskdb"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
```

### 2. 用户认证
添加 JWT 认证：
```python
from fastapi_users import FastAPIUsers
from fastapi_users.authentication import JWTAuthentication

# 配置认证
auth_backends = [JWTAuthentication(secret=SECRET, lifetime_seconds=3600)]
fastapi_users = FastAPIUsers(user_db, auth_backends, User, UserCreate, UserUpdate, UserDB)
```

### 3. 数据验证
增强数据验证：
```python
from pydantic import validator

class TaskCreate(BaseModel):
    title: str
    
    @validator('title')
    def title_must_not_be_empty(cls, v):
        if not v.strip():
            raise ValueError('标题不能为空')
        return v.strip()
```

### 4. 错误处理
添加全局异常处理：
```python
from fastapi import HTTPException
from fastapi.exception_handlers import http_exception_handler

@app.exception_handler(HTTPException)
async def custom_http_exception_handler(request, exc):
    return await http_exception_handler(request, exc)
```

### 5. 日志记录
添加结构化日志：
```python
import logging
from fastapi import Request

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    logger.info(f"Path: {request.url.path}, Method: {request.method}, Time: {process_time:.4f}s")
    return response
```

## 测试和部署

### 1. 单元测试
```python
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_create_task():
    response = client.post("/api/tasks", json={
        "title": "测试任务",
        "description": "这是一个测试任务"
    })
    assert response.status_code == 200
    assert response.json()["title"] == "测试任务"
```

### 2. Docker 部署
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 3. 环境配置
```python
from pydantic import BaseSettings

class Settings(BaseSettings):
    database_url: str = "sqlite:///./tasks.db"
    secret_key: str = "your-secret-key"
    debug: bool = False
    
    class Config:
        env_file = ".env"

settings = Settings()
```

## 故障排除

### 常见问题

1. **端口冲突**: 确保端口 8001 未被占用
2. **依赖安装失败**: 使用虚拟环境 `python -m venv venv`
3. **MCP 连接问题**: 检查防火墙设置和端口访问权限
4. **模板文件未找到**: 确保 `templates` 目录存在

### 调试技巧

1. **启用调试模式**:
```python
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001, reload=True, debug=True)
```

2. **查看日志**:
```bash
tail -f server.log
```

3. **API 测试**:
使用 Swagger UI (`http://localhost:8001/docs`) 测试 API 端点

## 总结

这个任务管理应用展示了如何将传统的 Web 应用与现代的 MCP 协议集成，为 AI 助手提供程序化访问能力。通过 FastAPI 的强大功能和 FastAPI-MCP 的无缝集成，开发者可以快速构建既有用户界面又有 AI 集成能力的应用程序。

项目的模块化设计使得扩展和维护变得简单，无论是添加新功能、集成数据库，还是部署到生产环境，都有清晰的路径和最佳实践可循。