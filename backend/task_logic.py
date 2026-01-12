"""Core logic for Todo task operations."""

import logging
from typing import Optional, List
from sqlmodel import Session, select
from db import engine
from models import Todo

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def add_task_logic(user_id: str, title: str, description: Optional[str] = None) -> dict:
    """Create a new task."""
    try:
        with Session(engine) as session:
            new_todo = Todo(
                user_id=user_id,
                title=title,
                description=description,
                completed=False
            )
            session.add(new_todo)
            session.commit()
            session.refresh(new_todo)
            return {
                "task_id": new_todo.id,
                "status": "created",
                "title": new_todo.title
            }
    except Exception as e:
        logger.error(f"Error in add_task: {e}")
        return {"status": "error", "message": str(e)}

async def list_tasks_logic(user_id: str, status: str = "all") -> List[dict]:
    """Retrieve tasks from the list based on status."""
    try:
        with Session(engine) as session:
            statement = select(Todo).where(Todo.user_id == user_id)
            if status == "pending":
                statement = statement.where(Todo.completed == False)
            elif status == "completed":
                statement = statement.where(Todo.completed == True)
            
            todos = session.exec(statement).all()
            return [
                {"id": t.id, "title": t.title, "completed": t.completed}
                for t in todos
            ]
    except Exception as e:
        logger.error(f"Error in list_tasks: {e}")
        return []

async def complete_task_logic(user_id: str, task_id: int) -> dict:
    """Mark a task as complete."""
    try:
        with Session(engine) as session:
            todo = session.get(Todo, task_id)
            if not todo or todo.user_id != user_id:
                return {"status": "error", "message": "Task not found"}
            
            todo.completed = True
            session.add(todo)
            session.commit()
            session.refresh(todo)
            return {
                "task_id": todo.id,
                "status": "completed",
                "title": todo.title
            }
    except Exception as e:
        logger.error(f"Error in complete_task: {e}")
        return {"status": "error", "message": str(e)}

async def delete_task_logic(user_id: str, task_id: int) -> dict:
    """Remove a task from the list."""
    try:
        with Session(engine) as session:
            todo = session.get(Todo, task_id)
            if not todo or todo.user_id != user_id:
                return {"status": "error", "message": "Task not found"}
            
            title = todo.title
            session.delete(todo)
            session.commit()
            return {
                "task_id": task_id,
                "status": "deleted",
                "title": title
            }
    except Exception as e:
        logger.error(f"Error in delete_task: {e}")
        return {"status": "error", "message": str(e)}

async def update_task_logic(user_id: str, task_id: int, title: Optional[str] = None, description: Optional[str] = None) -> dict:
    """Modify task title or description."""
    try:
        with Session(engine) as session:
            todo = session.get(Todo, task_id)
            if not todo or todo.user_id != user_id:
                return {"status": "error", "message": "Task not found"}
            
            if title:
                todo.title = title
            if description is not None:
                todo.description = description
            
            session.add(todo)
            session.commit()
            session.refresh(todo)
            return {
                "task_id": todo.id,
                "status": "updated",
                "title": todo.title
            }
    except Exception as e:
        logger.error(f"Error in update_task: {e}")
        return {"status": "error", "message": str(e)}
