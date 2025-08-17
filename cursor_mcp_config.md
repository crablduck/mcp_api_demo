# Cursor MCP配置指南

## 方法一：Claude Desktop配置（推荐）

1. **找到Claude Desktop配置文件**：
   ```bash
   # macOS
   ~/Library/Application Support/Claude/claude_desktop_config.json
   
   # Windows
   %APPDATA%/Claude/claude_desktop_config.json
   
   # Linux
   ~/.config/claude/claude_desktop_config.json
   ```

2. **添加MCP服务器配置**：
   ```json
   {
     "mcpServers": {
       "task-manager": {
         "command": "python",
         "args": ["/Users/xiejiawei/codeLearn/mcp/fastAPIMCP/task_manager_app/mcp_server_api.py"],
         "env": {
           "PYTHONPATH": "/Users/xiejiawei/codeLearn/mcp/fastAPIMCP/task_manager_app"
         }
       }
     }
   }
   ```

3. **重启Claude Desktop**

## 方法二：Cursor + MCP设置

### 1. 安装MCP依赖
```bash
pip install mcp fastapi-mcp
```

### 2. 创建Cursor工作区配置
在项目根目录创建 `.vscode/settings.json`：
```json
{
  "mcp.servers": {
    "task-manager": {
      "command": "python",
      "args": ["/Users/xiejiawei/codeLearn/mcp/fastAPIMCP/task_manager_app/mcp_server_api.py"],
      "cwd": "/Users/xiejiawei/codeLearn/mcp/fastAPIMCP/task_manager_app"
    }
  }
}
```

### 3. Cursor MCP扩展配置
如果Cursor支持MCP扩展，在扩展设置中添加：
```json
{
  "mcp.serverConfigs": [
    {
      "name": "task-manager",
      "command": "python",
      "args": ["/Users/xiejiawei/codeLearn/mcp/fastAPIMCP/task_manager_app/mcp_server_api.py"],
      "workingDirectory": "/Users/xiejiawei/codeLearn/mcp/fastAPIMCP/task_manager_app"
    }
  ]
}
```

## 方法三：手动启动MCP服务器

### 1. 启动FastAPI应用
```bash
cd /Users/xiejiawei/codeLearn/mcp/fastAPIMCP/task_manager_app
python main.py
```

### 2. 在Cursor中通过HTTP调用API
```typescript
// 在Cursor中可以直接调用HTTP API
const response = await fetch('http://localhost:8001/api/tasks', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    title: 'New task from Cursor',
    priority: 'high'
  })
});
```

## 可用的MCP工具

配置成功后，你将可以在Cursor中使用以下MCP工具：

- `list_tasks` - 列出所有任务
- `create_task` - 创建新任务
- `get_task` - 获取特定任务
- `update_task` - 更新任务
- `delete_task` - 删除任务
- `update_task_status` - 更新任务状态

## 使用示例

在Cursor中，你可以这样使用：

```markdown
// 通过MCP创建任务
@task-manager create_task {
  "title": "Fix cursor integration",
  "description": "Integrate MCP with Cursor IDE",
  "priority": "high"
}

// 列出所有高优先级任务
@task-manager list_tasks {
  "priority": "high"
}
```

## 故障排除

1. **确保Python路径正确**
2. **检查端口8001是否被占用**
3. **验证MCP服务器可以独立运行**：
   ```bash
   python mcp_server_api.py
   ```
4. **查看Cursor/Claude Desktop日志**

## 验证配置

运行此脚本验证MCP配置：
```bash
python mcp_client_examples.py
```

如果看到任务列表和创建操作，说明配置成功！