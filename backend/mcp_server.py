"""MCP Server for Todo task operations."""

from fastmcp import FastMCP
from task_logic import (
    add_task_logic,
    list_tasks_logic,
    complete_task_logic,
    delete_task_logic,
    update_task_logic
)

mcp = FastMCP("TodoManager")

@mcp.tool()
async def add_task(user_id: str, title: str, description: str = None) -> dict:
    """Create a new task."""
    return await add_task_logic(user_id, title, description)

@mcp.tool()
async def list_tasks(user_id: str, status: str = "all") -> list:
    """Retrieve tasks from the list."""
    return await list_tasks_logic(user_id, status)

@mcp.tool()
async def complete_task(user_id: str, task_id: int) -> dict:
    """Mark a task as complete."""
    return await complete_task_logic(user_id, task_id)

@mcp.tool()
async def delete_task(user_id: str, task_id: int) -> dict:
    """Remove a task from the list."""
    return await delete_task_logic(user_id, task_id)

@mcp.tool()
async def update_task(user_id: str, task_id: int, title: str = None, description: str = None) -> dict:
    """Modify task title or description."""
    return await update_task_logic(user_id, task_id, title, description)

if __name__ == "__main__":
    mcp.run()
