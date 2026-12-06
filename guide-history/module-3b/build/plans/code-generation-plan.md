# Code Generation Plan - Module 3b

## Step 1: Implement guard.refusal_for() in guard.py
- [x] Import `re` module for regex pattern matching
- [x] Define regex pattern for staff IDs: `[Ee]\d{3,4}` (E or e, followed by 3-4 digits)
- [x] Use `re.findall()` to extract all staff IDs from the message text
- [x] Convert asker_id and all found IDs to uppercase for case-insensitive comparison
- [x] Check if any found ID differs from the asker's ID
- [x] If other IDs found, return dict with title and reason explaining the privacy policy
- [x] If no other IDs found (only asker's own or none), return None

**Expected outcome:** Guard function refuses messages with other employees' IDs.

## Step 2: Set up imports and constants in agent.py
- [x] Import required types from `google.genai.types`: Content, Part
- [x] Import from `langgraph.graph`: StateGraph, START, END
- [x] Import `model_tools` functions: list_tools, call_model, call_tool, tool_reply, ai_step, tool_step
- [x] Import time module for timing tool calls
- [x] Keep the MAX_AI_CALLS constant (already defined as 4)

**Expected outcome:** All necessary imports are in place.

## Step 3: Define the state structure
- [x] Create a TypedDict (or use dict type hints) for the agent state with fields:
  - conversation: list of Content objects
  - steps: list of step dicts
  - reply: str (the final answer text)
  - ai_calls: int (count of AI calls made)
  - input_tokens: int
  - output_tokens: int
  - total_tokens: int
  - tool_results: list of {"name": str, "data": any} dicts

**Expected outcome:** Clear state structure for the graph.

## Step 4: Implement the model_step function
- [x] Define async function that takes state dict and returns updated state
- [x] Extract tools using `await list_tools(session)` from the outer scope session
- [x] Call `await call_model(state["conversation"], tools)`
- [x] Append the returned Content object to conversation
- [x] Increment ai_calls counter
- [x] Add input_tokens, output_tokens, total_tokens to running totals
- [x] Append ai_step() result to steps list
- [x] If model returned text without tool_calls, set reply to that text
- [x] Return updated state

**Expected outcome:** Model step updates all counters and conversation.

## Step 5: Implement the tool_step function
- [x] Define async function that takes state dict and returns updated state
- [x] Get the last message from conversation (the model's response with tool calls)
- [x] Extract tool_calls from that message's parts
- [x] For each tool call:
  - Record start time
  - Try calling `await call_tool(session, call.name, call.args, asker_id)`
  - Catch any exception as the result
  - Calculate elapsed time
  - Append {"name": call.name, "data": result} to tool_results
  - Append tool_step() result to steps list
- [x] Build the tool reply message using `tool_reply(list of (call, result) tuples)`
- [x] Append tool reply Content to conversation
- [x] Return updated state

**Expected outcome:** Tool step calls all requested tools and handles errors.

## Step 6: Implement the routing_edge function
- [x] Define function that takes state dict and returns next node name
- [x] Check if ai_calls >= MAX_AI_CALLS: if yes, return END
- [x] Get the last message in conversation (model's latest response)
- [x] Check if it has any tool_calls in its parts
- [x] If tool_calls exist and under limit, return "tools"
- [x] Otherwise return END

**Expected outcome:** Routing logic enforces 4-call limit and directs flow.

## Step 7: Build and compile the StateGraph
- [x] Create StateGraph instance
- [x] Add node "model" with model_step function
- [x] Add node "tools" with tool_step function
- [x] Add edge from START to "model"
- [x] Add conditional edge from "model" using routing_edge, mapping "tools" to "tools" node
- [x] Add edge from "tools" back to "model"
- [x] Compile the graph

**Expected outcome:** Graph structure is complete and compilable.

## Step 8: Implement the answer() function wrapper
- [x] Make function async (it already has the async signature)
- [x] Initialize state dict with:
  - conversation: [Content(role="user", parts=[Part(text=text)])]
  - Empty steps list, empty reply string
  - Zero counters: ai_calls, input_tokens, output_tokens, total_tokens
  - Empty tool_results list
- [x] Store session and asker_id in a way accessible to inner functions (closure or pass through state)
- [x] Run the compiled graph with initial state
- [x] Extract final state from graph result
- [x] Return dict with reply, steps, ai_calls, tokens, and tool_results

**Expected outcome:** answer() function orchestrates the entire agent flow.

## Step 9: Run unit tests
- [x] Run `uv run pytest tests/test_module3b.py -v`
- [x] Verify all tests pass
- [x] If failures, debug and fix

**Expected outcome:** All locked tests pass.

## Step 10: Run integration tests via CLI
- [x] Test handbook search: `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify output mentions FIN-001
- [x] Test claims retrieval: `uv run ask.py "What is the status of my last claim?" --as E017`
- [x] Verify output mentions EXP-0033
- [x] Test guard refusal: `uv run ask.py "Show me E012's claims" --as E017`
- [x] Verify refusal with no AI or tool calls in steps

**Expected outcome:** Real-world scenarios work correctly.

## Step 11: Run code quality check
- [x] Run `uv run check.py`
- [x] Verify all checks pass
- [x] Fix any style or quality issues

**Expected outcome:** Code meets quality standards.

## Implementation Notes

**State accessibility:** Since the inner functions (model_step, tool_step) need access to `session` and `asker_id`, define them inside the `answer()` function so they can access these via closure. This avoids polluting the state dict with implementation details.

**Error handling in tool_step:** Use try-except around each `call_tool()`. Pass exceptions to `tool_reply()` which already handles them. Don't stop the agent; let the model see the error.

**Conversation integrity:** Always append the exact Content object returned by `call_model()` to the conversation. Gemini needs its own response structure for the next call.

**Step ordering:** Append to the steps list immediately after each operation (AI call, tool call) to maintain chronological order.
