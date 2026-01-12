# Specification: Phase 3 - AI Chatbot with MCP & Agents SDK

## Goal
Implement a conversational interface for the Todo application using a stateless architecture powered by OpenAI Agents SDK, Model Context Protocol (MCP), and OpenAI ChatKit.

## Architecture
- **Frontend**: OpenAI ChatKit for the user interface.
- **Assistant logic**: OpenAI Agents SDK (Agent + Runner).
- **Tooling**: Official MCP SDK implementing a server with task CRUD tools.
- **Persistence**: Neon PostgreSQL for conversation history and task state.
- **Statelessness**: The FastAPI server holds no session state; all history is retrieved from the DB per request.

## Database Models
- **Conversation**: `id`, `user_id`, `created_at`, `updated_at`.
- **Message**: `id`, `conversation_id`, `user_id`, `role` (user/assistant), `content`, `created_at`.

## MCP Tools
1. `add_task(user_id, title, description)`
2. `list_tasks(user_id, status)`
3. `complete_task(user_id, task_id)`
4. `delete_task(user_id, task_id)`
5. `update_task(user_id, task_id, title, description)`

## Agent Behavior
- **Persona**: Polite and friendly assistant.
- **Intent**: Automatically map natural language to the appropriate MCP tool.
- **Confirmation**: Always confirm actions taken.
- **Logic**: Use the OpenAI Agents SDK to coordinate tool calls and history.

## Endpoints
- `POST /api/{user_id}/chat`: Main entry point for natural language interaction.

## Success Criteria
- User can create/list/update/delete tasks via chat.
- Chat history is preserved across sessions via the database.
- Agent identifies tasks and tools correctly without manual coding of routing logic.
