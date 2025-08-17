#!/bin/bash

# Task Manager MCP Installation Script
# This script helps you install and configure the Task Manager MCP server

echo "🎯 Task Manager MCP Installation Script"
echo "======================================="

# Get the current directory
CURRENT_DIR=$(pwd)
MCP_SERVER_PATH="$CURRENT_DIR/mcp_server.py"

# Check if mcp_server.py exists
if [ ! -f "$MCP_SERVER_PATH" ]; then
    echo "❌ Error: mcp_server.py not found in current directory"
    echo "Please run this script from the task_manager_app directory"
    exit 1
fi

# Make mcp_server.py executable
chmod +x "$MCP_SERVER_PATH"
echo "✅ Made mcp_server.py executable"

# Detect operating system for Claude Desktop config path
OS=$(uname -s)
case $OS in
    Darwin)
        CONFIG_DIR="$HOME/Library/Application Support/Claude"
        ;;
    Linux)
        CONFIG_DIR="$HOME/.config/Claude"
        ;;
    CYGWIN*|MINGW*|MSYS*)
        CONFIG_DIR="$APPDATA/Claude"
        ;;
    *)
        echo "❌ Unsupported operating system: $OS"
        exit 1
        ;;
esac

CONFIG_FILE="$CONFIG_DIR/claude_desktop_config.json"

echo "📍 Detected OS: $OS"
echo "📁 Claude Desktop config directory: $CONFIG_DIR"

# Create config directory if it doesn't exist
if [ ! -d "$CONFIG_DIR" ]; then
    echo "📁 Creating Claude Desktop config directory..."
    mkdir -p "$CONFIG_DIR"
fi

# Check if config file exists
if [ ! -f "$CONFIG_FILE" ]; then
    echo "📝 Creating new Claude Desktop config file..."
    echo '{"mcpServers": {}}' > "$CONFIG_FILE"
fi

# Backup existing config
cp "$CONFIG_FILE" "$CONFIG_FILE.backup.$(date +%Y%m%d_%H%M%S)"
echo "💾 Backed up existing config to: $CONFIG_FILE.backup.$(date +%Y%m%d_%H%M%S)"

# Create the MCP server configuration
cat > /tmp/task_manager_mcp_config.json << EOF
{
  "mcpServers": {
    "task-manager": {
      "command": "python",
      "args": ["$MCP_SERVER_PATH"],
      "env": {
        "PYTHONPATH": "$CURRENT_DIR"
      }
    }
  }
}
EOF

# Merge configurations (simple approach - replace mcpServers section)
python3 << EOF
import json
import sys

# Read existing config
try:
    with open('$CONFIG_FILE', 'r') as f:
        existing_config = json.load(f)
except:
    existing_config = {}

# Read new config
with open('/tmp/task_manager_mcp_config.json', 'r') as f:
    new_config = json.load(f)

# Merge mcpServers
if 'mcpServers' not in existing_config:
    existing_config['mcpServers'] = {}

existing_config['mcpServers']['task-manager'] = new_config['mcpServers']['task-manager']

# Write back
with open('$CONFIG_FILE', 'w') as f:
    json.dump(existing_config, f, indent=2)

print('✅ MCP server configuration added successfully')
EOF

# Clean up temporary file
rm /tmp/task_manager_mcp_config.json

echo ""
echo "🎉 Installation Complete!"
echo "========================"
echo ""
echo "Next steps:"
echo "1. Restart Claude Desktop to load the new MCP server"
echo "2. Test the connection by asking Claude to 'list all tasks'"
echo ""
echo "Available MCP tools:"
echo "- list_tasks: List and filter tasks"
echo "- create_task: Create new tasks"
echo "- get_task: Get task details"
echo "- update_task: Update task properties"
echo "- delete_task: Delete tasks"
echo "- update_task_status: Quick status updates"
echo ""
echo "Configuration file location: $CONFIG_FILE"
echo "MCP Server path: $MCP_SERVER_PATH"
echo ""
echo "For manual configuration, see: mcp_setup_guide.md"