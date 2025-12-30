# MCP Integration Guide - MiniMax Agent

## Overview

The Model Context Protocol (MCP) allows your MiniMax agent to connect to external tools and services.

## Supported MCP Servers

### Pre-configured Servers

| Server | Type | Description | Install |
|--------|------|-------------|---------|
| `context7` | npx | Library documentation | `@upstash/context7-mcp` |
| `mermaid` | npx | Diagram generation | `claude-mermaid` |
| `playwright` | npx | Browser automation | `@playwright/mcp@latest` |
| `memory` | npx | Knowledge graph | `@modelcontextprotocol/server-memory` |

### Custom MCP Servers

```json
{
  "mcpServers": {
    "custom-server": {
      "command": "npx",
      "args": ["-y", "your-mcp-package"],
      "env": {
        "API_KEY": "${API_KEY}"
      },
      "disabled": false
    }
  }
}
```

## Integration Examples

### Loading MCP Tools

```python
from mini_agent.tools.mcp_loader import load_mcp_tools_async

async def create_agent_with_mcp():
    # Cargar herramientas MCP
    mcp_tools = await load_mcp_tools_async("config/mcp.json")

    # Crear agente con herramientas MCP
    agent = Agent(
        llm_client=client,
        system_prompt="You have access to MCP tools.",
        tools=mcp_tools,  # Add MCP tools here
        max_steps=50,
    )

    return agent
```

### Using Context7 for Documentation

```python
# En tu agent, puedes preguntar:
# "How do I use async/await in Python? Use context7 to get current docs"
```

### Using Memory Server

```python
# Persist knowledge across sessions
agent.add_user_message("Remember that the user prefers detailed explanations")
```

## Configuration Reference

### STDIO Connection

```json
{
  "mcpServers": {
    "server-name": {
      "command": "npx",
      "args": ["-y", "package"],
      "env": {},
      "disabled": false
    }
  }
}
```

### SSE Connection

```json
{
  "mcpServers": {
    "server-name": {
      "type": "sse",
      "url": "https://your-server.com/sse",
      "headers": {
        "Authorization": "Bearer ${TOKEN}"
      }
    }
  }
}
```

### HTTP Connection

```json
{
  "mcpServers": {
    "server-name": {
      "type": "http",
      "url": "https://your-server.com/mcp",
      "headers": {
        "X-API-Key": "${API_KEY}"
      }
    }
  }
}
```

## Troubleshooting

### Connection Failed

```bash
# Test server manually
npx -y your-mcp-package --help

# Check logs
cat ~/.mini-agent/logs/*.log
```

### Tool Not Available

Ensure the MCP server is not disabled in config:

```json
{
  "mcpServers": {
    "server-name": {
      "disabled": false
    }
  }
}
```

### Timeout Issues

Increase timeout in configuration:

```json
{
  "mcp": {
    "connect_timeout": 30.0,
    "execute_timeout": 120.0,
    "sse_read_timeout": 300.0
  }
}
```
