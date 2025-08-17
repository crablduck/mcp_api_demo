#!/usr/bin/env python3
import json
import os

# Update Claude Desktop config to use the API-connected MCP server
config_file = os.path.expanduser("~/Library/Application Support/Claude/claude_desktop_config.json")

try:
    with open(config_file, 'r') as f:
        config = json.load(f)
except:
    config = {"mcpServers": {}}

# Update the task-manager server to use the API version
config["mcpServers"]["task-manager"] = {
    "command": "python",
    "args": ["/Users/xiejiawei/codeLearn/mcp/fastAPIMCP/task_manager_app/mcp_server_api.py"],
    "env": {
        "PYTHONPATH": "/Users/xiejiawei/codeLearn/mcp/fastAPIMCP/task_manager_app"
    }
}

with open(config_file, 'w') as f:
    json.dump(config, f, indent=2)

print("✅ Updated Claude Desktop config to use API-connected MCP server")
print(f"Config file: {config_file}")
print("\nNow restart Claude Desktop and your MCP will see all your actual tasks!")