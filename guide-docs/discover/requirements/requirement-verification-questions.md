# Requirements Verification Questions - Module 3b

## Question 1: Staff ID pattern matching
When detecting staff IDs to enforce the guard, should the code:
- A. Match only the pattern `E` followed by exactly 3 digits (E012, e012) ✓ **Recommended**
- B. Match `E` followed by any number of digits (E1, E0123)
- C. Match any letter followed by 3 digits (A012, B012)
- D. Other (please describe)

**Reason:** The module examples and test cases show E012/e012 format. Matching exactly 3 digits prevents false positives and aligns with the existing employee data format.

[Answer]:D - Match only pattern 'E' followed by three or four digits, case insensitive.

---

## Question 2: What if the message contains multiple different staff IDs?
If a message says "Compare E012's claims with E013's claims":
- A. Refuse the message because it names any other employee's ID ✓ **Recommended**
- B. Refuse only if none of the IDs match the asker's ID
- C. Allow if at least one ID is the asker's own
- D. Other (please describe)

**Reason:** The security requirement is to prevent access to other employees' data. Even if the asker mentions their own ID, mentioning others should still be refused.

[Answer]:A

---

## Question 3: LangGraph state structure
The agent's state should track:
- A. Only conversation (messages) and step count ✓ **Recommended**
- B. Conversation, steps list, reply text, counters, and tool results
- C. Just the conversation history
- D. Other (please describe)

**Reason:** LangGraph state needs the conversation (Content objects), accumulated steps, the reply, AI call count, token counters, and tool results to build the final return dict. All changes must happen in nodes, not edges.

[Answer]:B

---

## Question 4: Agent loop termination
The agent should stop when:
- A. The model returns text without tool calls, OR 4 AI calls are reached ✓ **Recommended**
- B. Only when the model returns text
- C. Only when 4 AI calls are reached
- D. Other (please describe)

**Reason:** The model may answer immediately without tools, or may need several tool calls. The 4-call limit is a safety guardrail to prevent runaway loops and cost.

[Answer]:A

---

## Question 5: What if a tool call fails?
When `call_tool()` raises an error:
- A. Pass the error back to the model in tool_reply() and let it continue ✓ **Recommended**
- B. Stop the agent and return an error response immediately
- C. Retry the tool call once before passing the error
- D. Other (please describe)

**Reason:** The model can see the error and either try a different tool or explain the problem to the user. This matches how `tool_reply()` handles exceptions (it accepts result_or_error).

[Answer]:A

---

## Question 6: Steps order
The steps list should contain:
- A. Each AI call and each tool call, in chronological order ✓ **Recommended**
- B. All AI calls first, then all tool calls
- C. Only tool calls (AI calls are implicit)
- D. Other (please describe)

**Reason:** The test explicitly checks that steps are `["ai", "tool", "ai"]` for one tool call. The user needs to see what happened in the order it happened.

[Answer]:A

---

## Assumptions
1. The MCP server and tools (`search_handbook`, `get_my_expense_claims`) are working correctly from earlier modules.
2. The staff ID pattern is case-insensitive (E012 and e012 are the same).
3. Tool results are JSON-serializable data (lists, dicts, strings, numbers).
4. The conversation history format follows Gemini's `types.Content` with role and parts.
5. Token and usage tracking is additive across multiple AI calls in one agent run.
