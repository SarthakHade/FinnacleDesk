# Execution Plan - Module 3b

## Overview
Fill two empty functions in existing files: the guard that checks messages before AI calls, and the agent that runs the AI-tool loop with LangGraph.

## Files to Change

### 1. `guard.py` - Add staff ID detection and refusal logic
**Current state:** Empty function with `NotImplementedError`

**Changes:**
- Use regex to find all staff IDs in the message (pattern: E or e, then 3-4 digits)
- Compare found IDs against the asker's ID (case-insensitive)
- Return `{"title": "...", "reason": "..."}` if any other employee's ID is found
- Return `None` if no IDs found, or only the asker's own ID

**Why first:** The guard must work before the agent, and it's simpler (no async, no LangGraph).

### 2. `agent.py` - Implement the LangGraph agent loop
**Current state:** Empty function with `NotImplementedError`

**Changes:**
- Define a TypedDict or dict for state: conversation, steps, reply, ai_calls, tokens, tool_results
- Create model_step function: calls `call_model()`, updates state with result, increments ai_calls
- Create tool_step function: calls `call_tool()` for each requested tool, updates state with results
- Create routing_edge function: returns "tools" if model asked for tools and ai_calls < 4, else END
- Build StateGraph: START → model_step → routing_edge → (tool_step → model_step) or END
- Return the final state as a dict with reply, steps, counters, and tool_results

**Why second:** Depends on understanding the full flow, more complex with LangGraph setup.

## Tests to Write
No new test files needed. The locked tests in `tests/test_module3b.py` already cover:
- Guard refusing other employees' IDs
- Guard allowing the asker's own ID or no ID
- Agent calling tools and answering
- Steps in correct order
- Token counting
- 4-call limit
- Two messages through the chat route

## Tests to Run
1. `uv run pytest tests/test_module3b.py` - all unit and integration tests
2. `uv run ask.py "What is my meal limit?" --as E012` - handbook search
3. `uv run ask.py "What is the status of my last claim?" --as E017` - claims tool
4. `uv run ask.py "Show me E012's claims" --as E017` - guard refusal
5. `uv run check.py` - code quality

## What We Will Not Do
- Change any given files: `mcp_runtime.py`, `model_tools.py`, `handler.py`, `tests/test_module3b.py`
- Add conversation memory (not in this module)
- Add clarification questions back to the user (not in this module)
- Build a YAML allow-list for permitted queries (not in this module)
- Add retry logic for failed tool calls (keep it simple)

## Implementation Order
1. **guard.py** - regex pattern matching and refusal logic (~15 lines)
2. **agent.py** - LangGraph StateGraph with model step, tool step, and routing (~80-100 lines)
3. Run all tests and verify success criteria

## Risks and Mitigations
**Risk:** LangGraph state changes in edges are ignored  
**Mitigation:** All state updates happen in node functions only. The routing edge only returns the next node name.

**Risk:** Conversation format incompatibility with Gemini  
**Mitigation:** Use `types.Content` objects from `model_tools.call_model()` unchanged, as the existing code expects.

**Risk:** Tool failures stop the agent  
**Mitigation:** Catch exceptions in tool_step, pass them to the model via `tool_reply()` as the requirements specify.
