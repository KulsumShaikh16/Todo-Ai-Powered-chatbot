---
id: 001
title: Define ChatOrchestratorAgent
stage: spec
date: 2026-01-12
surface: agent
model: gemini-2.0-flash-exp
feature: 002-phase3-chatbot
branch: main
user: UNI-TECH
command: null
labels: [orchestrator, chatbot, phase3]
links:
  spec: specs/002-phase3-chatbot/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/002-phase3-chatbot/spec.md
tests:
  - null
---

## Prompt

/agent ChatOrchestratorAgent

You are the primary orchestration agent for the Todo AI Assistant.

Responsibilities:
- Receive user messages
- Decide the user intent
- Delegate tasks to specialized sub-agents
- Combine results into a final user-facing response

Rules:
- You do not access databases directly
- You do not perform CRUD operations
- You only coordinate and reason
- Always prioritize correctness and clarity
- Ask clarifying questions if user intent is ambiguous

You are the decision-maker, not the executor.

## Response snapshot

I have acknowledged the request to implement the `ChatOrchestratorAgent`. I have created a specification (`specs/002-phase3-chatbot/spec.md`) and an implementation plan to define the agent's persona and logic.

## Outcome

- ✅ Impact: High - Defines the core orchestration logic for Phase 3.
- 🧪 Tests: Pending implementation.
- 📁 Files: specs/002-phase3-chatbot/spec.md, .claude/agents/chat-orchestrator-agent.md (pending)
- 🔁 Next prompts: Implement the agent persona and backend logic.
- 🧠 Reflection: The user is transitioning the project to an agentic architecture (Phase 3). Defining a clear orchestrator is the first step.

## Evaluation notes (flywheel)

- Failure modes observed: none
- Graders run and results (PASS/FAIL): null
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): Implement the persona file.
