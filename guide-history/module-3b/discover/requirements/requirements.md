# Requirements - Module 3b: Guard and Agent

## Goal
Add an AI agent to FinnacleDesk that uses tools to answer questions. The agent calls the AI model to decide which tool to use, calls that tool, and repeats until it has an answer. Two code-enforced guardrails protect against misuse and runaway costs.

## Functional Requirements

### FR1: Guard - Refuse other employees' data requests
**What:** Before any AI call, check if the message names a staff ID (like E012 or e012) other than the asker's own. If it does, refuse immediately with a clear title and reason.

**How:** `guard.refusal_for(text, asker_id)` returns `{"title": "...", "reason": "..."}` if the message contains another employee's ID, otherwise `None`. Staff IDs are the letter E followed by 3 or 4 digits, case-insensitive.

**Test:** `"Show me E012's claims"` from E017 is refused. `"Show me my claims"` or `"Show me E017's claims"` from E017 is not refused.

### FR2: Agent - Answer with tools
**What:** The agent is a loop: the model decides which tool to call, the desk calls it, and the model uses the result. This continues until the model answers in words or hits the safety limit.

**How:** `agent.answer(session, text, asker_id)` builds a LangGraph StateGraph with:
- A model step that calls `call_model()` with the conversation and tools
- A tool step that calls each requested tool via `call_tool(session, name, args, asker_id)`
- A routing edge: if the model asked for tools and fewer than 4 AI calls have been made, go to the tool step; otherwise end

**Test:** `"What is my meal limit?"` from E012 searches the handbook and cites FIN-001. `"What is the status of my last claim?"` from E017 calls `get_my_expense_claims` and mentions EXP-0033.

### FR3: Return structured results
**What:** The agent returns the answer text, the steps in order, and usage counters.

**How:** Return a dict with:
- `reply`: the model's final text ("" if stopped at the limit)
- `steps`: list of `{"kind": "ai"|"tool"|"search", "title": "...", ...}` in chronological order
- `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: summed across all AI calls
- `tool_results`: list of `{"name": tool_name, "data": result}` for citations

**Test:** After one tool call, steps are `["ai", "tool", "ai"]`. Token counts add up correctly. The refused message has only a `"refusal"` step.

## Guardrails (Code-Enforced)

### GR1: No other employees' data
A message naming another employee's ID must be refused **before any AI call or tool call**. This prevents prompt injection: even if the model is tricked, the guard runs first. If a message mentions multiple IDs and any of them are not the asker's, refuse.

**Code enforcement:** `handler.py` calls `guard.refusal_for()` before `agent.answer()`. The guard uses a regex to find all staff IDs (E + 3-4 digits, case-insensitive) and refuses if any differ from `asker_id`.

**Test:** `"Show me E012's claims"` from E017 returns a refusal step. The test verifies the fake model was never called (`model.calls == 0`).

### GR2: Maximum 4 AI calls per message
The agent must stop after 4 AI calls, even if the model keeps asking for tools. This prevents a confused model from looping and spending money.

**Code enforcement:** The state tracks `ai_calls`. The routing edge goes to END if `ai_calls >= 4`, regardless of what the model asked for.

**Test:** A fake model that never stops asking for tools is given to the agent. The test verifies `model.calls <= 4`.

## LangGraph Implementation Details

**State changes only in nodes:** LangGraph ignores state changes in edges. All updates to `reply`, `steps`, `ai_calls`, tokens, and `tool_results` happen inside the model step or tool step functions.

**Conversation format:** The conversation is a list of Gemini `types.Content` objects. Start with the user's message: `[types.Content(role="user", parts=[types.Part(text=text)])]`. Append the model's Content object unchanged after each AI call. Use `tool_reply()` to add tool results.

**Tool failures:** If `call_tool()` raises an exception, catch it, pass it to the model in `tool_reply()` as an error, and let the model continue. The model can explain the problem or try a different approach.

## What Will Not Be Built
- Conversation memory across messages (Module 3 full build)
- Questions back to the user for clarification (Module 3 full build)
- YAML allow-list for permitted queries (Module 3 full build)
- Retry logic for failed tool calls (keep it simple; one attempt per tool)

## Testing Strategy
1. **Unit tests:** `tests/test_module3b.py` (locked) tests guard refusal, agent loop, step order, token counting, and the 4-call limit.
2. **Integration test:** Two messages through the chat page's route verify that each message gets a fresh MCP connection.
3. **CLI tests:** Run `ask.py` with specific questions to verify handbook search, claims retrieval, and guard refusal in real use.
4. **Code check:** `uv run check.py` verifies code style and structure.
