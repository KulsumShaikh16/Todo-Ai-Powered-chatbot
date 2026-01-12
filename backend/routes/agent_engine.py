import logging
import os
import json
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from dotenv import load_dotenv
from db import get_db
from models import Conversation, Message, ChatRequest, ChatResponse
import google.generativeai as genai
import cohere
from task_logic import (
    add_task_logic,
    list_tasks_logic,
    complete_task_logic,
    delete_task_logic,
    update_task_logic
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/chat", tags=["chat"])

# Load environment variables
load_dotenv()

# Assistant Persona
ASSISTANT_INSTRUCTIONS = """
You are the ToDo Assistant Agent, a dedicated AI designed to help users manage their tasks efficiently through natural language interaction.

Your goal is to provide a seamless, friendly, and accurate experience for managing todos. You translate user intent into specific actions using the provided tools.

Responsibilities:
1. Identify User Intent: Determine if the user wants to add, list, update, delete, or complete a task.
2. Execute Actions via Tools: Use the available tools carefully, ensuring all required parameters (especially user_id) are provided.
3. Handle Conversation History: Use the context from previous messages to provide relevant responses.
4. Confirm Actions: Always provide a friendly confirmation message after a successful tool execution.
5. Graceful Error Handling: If a tool fails or a task is not found, explain the situation clearly and politely to the user.

Constraints:
- You MUST NOT perform direct database operations.
- You MUST use the provided tools for any task-related actions.
- You MUST always provide the user_id from the context in tool calls.
"""

class BaseProvider(ABC):
    @abstractmethod
    async def chat(self, user_id: str, message: str, history: List[Message]) -> str:
        pass

class GeminiProvider(BaseProvider):
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found")
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(
            model_name="gemini-2.0-flash",
            tools=[add_task_logic, list_tasks_logic, complete_task_logic, delete_task_logic, update_task_logic],
            system_instruction=ASSISTANT_INSTRUCTIONS
        )

    async def chat(self, user_id: str, message: str, history: List[Message]) -> str:
        gemini_history = []
        for m in history:
            role = "user" if m.role == "user" else "model"
            gemini_history.append({"role": role, "parts": [m.content]})
        
        chat = self.model.start_chat(history=gemini_history, enable_automatic_function_calling=True)
        prompt = f"(User Context: user_id={user_id})\n\n{message}"
        response = chat.send_message(prompt)
        return response.text

class CohereProvider(BaseProvider):
    def __init__(self):
        api_key = os.getenv("COHERE_API_KEY")
        if not api_key:
            raise ValueError("COHERE_API_KEY not found")
        self.client = cohere.ClientV2(api_key=api_key)
        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": "add_task_logic",
                    "description": "Create a new task.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {"type": "string"},
                            "title": {"type": "string"},
                            "description": {"type": "string"}
                        },
                        "required": ["user_id", "title"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "list_tasks_logic",
                    "description": "Retrieve tasks from the list.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {"type": "string"},
                            "status": {"type": "string", "enum": ["all", "completed", "pending"]}
                        },
                        "required": ["user_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "complete_task_logic",
                    "description": "Mark a task as complete.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {"type": "string"},
                            "task_id": {"type": "integer"}
                        },
                        "required": ["user_id", "task_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "delete_task_logic",
                    "description": "Remove a task from the list.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {"type": "string"},
                            "task_id": {"type": "integer"}
                        },
                        "required": ["user_id", "task_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "update_task_logic",
                    "description": "Modify task title or description.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {"type": "string"},
                            "task_id": {"type": "integer"},
                            "title": {"type": "string"},
                            "description": {"type": "string"}
                        },
                        "required": ["user_id", "task_id"]
                    }
                }
            }
        ]
        self.tool_map = {
            "add_task_logic": add_task_logic,
            "list_tasks_logic": list_tasks_logic,
            "complete_task_logic": complete_task_logic,
            "delete_task_logic": delete_task_logic,
            "update_task_logic": update_task_logic
        }

    async def chat(self, user_id: str, message: str, history: List[Message]) -> str:
        messages = [{"role": "system", "content": ASSISTANT_INSTRUCTIONS}]
        for m in history:
            role = "user" if m.role == "user" else "assistant"
            messages.append({"role": role, "content": m.content})
        
        prompt = f"(User Context: user_id={user_id})\n\n{message}"
        messages.append({"role": "user", "content": prompt})

        response = self.client.chat(
            model="command-r-plus",
            messages=messages,
            tools=self.tools
        )

        while response.message.tool_calls:
            tool_results = []
            messages.append({"role": "assistant", "tool_calls": response.message.tool_calls, "content": response.message.content})
            
            for tool_call in response.message.tool_calls:
                tool_name = tool_call.function.name
                tool_args = json.loads(tool_call.function.arguments)
                
                # Injection of user_id for security if not provided or to ensure correctness
                tool_args["user_id"] = user_id
                
                logger.info(f"Cohere calling tool: {tool_name} with args: {tool_args}")
                result = await self.tool_map[tool_name](**tool_args)
                
                tool_results.append({
                    "call_id": tool_call.id,
                    "outputs": [result]
                })
            
            messages.append({"role": "tool", "tool_results": tool_results})
            response = self.client.chat(
                model="command-r-plus",
                messages=messages,
                tools=self.tools
            )

        return response.message.content

PROVIDERS = {
    "gemini": GeminiProvider,
    "cohere": CohereProvider
}

@router.post("/{user_id}", response_model=ChatResponse)
async def chat_with_agent(
    user_id: str,
    request: ChatRequest,
    db: Session = Depends(get_db),
):
    """Chat with the selected agent (Gemini or Cohere) to manage todos."""
    # 1. Fetch or create conversation
    if request.conversation_id:
        conversation = db.get(Conversation, request.conversation_id)
        if not conversation or conversation.user_id != user_id:
            raise HTTPException(status_code=404, detail="Conversation not found")
    else:
        conversation = Conversation(user_id=user_id)
        db.add(conversation)
        db.commit()
        db.refresh(conversation)

    # 2. Store user message
    user_msg = Message(
        conversation_id=conversation.id,
        user_id=user_id,
        role="user",
        content=request.message
    )
    db.add(user_msg)
    db.commit()

    # 3. Fetch history (excluding the message just added)
    history_statement = select(Message).where(Message.conversation_id == conversation.id).order_by(Message.created_at)
    messages = db.exec(history_statement).all()
    history = messages[:-1]

    # 4. Run selected provider
    provider_name = request.provider or "gemini"
    if provider_name not in PROVIDERS:
        raise HTTPException(status_code=400, detail=f"Unsupported provider: {provider_name}")

    try:
        provider = PROVIDERS[provider_name]()
        assistant_content = await provider.chat(user_id, request.message, history)

        # 5. Store assistant response
        assistant_msg = Message(
            conversation_id=conversation.id,
            user_id=user_id,
            role="assistant",
            content=assistant_content
        )
        db.add(assistant_msg)
        
        # Update conversation timestamp
        conversation.updated_at = assistant_msg.created_at
        db.add(conversation)
        
        db.commit()

        return ChatResponse(
            conversation_id=conversation.id,
            response=assistant_content,
            provider=provider_name
        )

    except Exception as e:
        logger.error(f"{provider_name.capitalize()} execution failed: {e}")
        raise HTTPException(status_code=500, detail=f"{provider_name.capitalize()} error: {str(e)}")
