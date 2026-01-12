---
name: MCPToolSkill
description: Enables the AI agent to interact with a local MCP server that exposes task management tools. Handles parameter mapping and response formatting.
---

# MCPToolSkill

This skill provides the bridge between the AI Agent (OpenAI Agents SDK) and the Official MCP Server.

## Capabilities

### 1. Tool Mapping
- Automatically maps AI model function calls to the corresponding MCP tool endpoints:
  - `add_task` -> `mcp://tasks/add`
  - `list_tasks` -> `mcp://tasks/list`
  - `complete_task` -> `mcp://tasks/complete`
  - `delete_task` -> `mcp://tasks/delete`
  - `update_task` -> `mcp://tasks/update`

### 2. Parameter Validation
- Ensures that every tool call includes the mandatory `user_id`.
- Validates that `task_id` is an integer where required.
- Sanitizes `title` and `description` strings.

### 3. Response Formatting
- Transforms raw MCP tool output into a format suitable for the AI model's "tool_results" block.
- Handles error responses from the MCP server by providing a clear, text-based explanation for the agent to relay to the user.

## Integration Logic (Pseudo-code)
```python
async def execute_mcp_tool(tool_name: str, params: dict):
    # Connect to local MCP server via stdio or SSE
    # Send tool request
    # Return result to Agent Runner
```
