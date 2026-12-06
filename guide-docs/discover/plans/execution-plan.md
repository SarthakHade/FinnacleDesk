# Execution Plan: Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py` (modify)
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. This is the only application code change required.

**What will be added:**
- An empty Pydantic input model class `GetMyExpenseClaimsInput` (no fields)
- A helper function to read and filter expense_claims.csv
- The `@mcp.tool()` decorated function `get_my_expense_claims` with its docstring for the AI model

## Tests to Write

No new test files are needed. The locked test file `tests/test_module3a.py` already contains 7 tests that cover all requirements:
- Tool exists in the MCP server's tool list
- Employee sees only their own claims
- Claims are sorted newest first
- Each claim has all 8 required fields
- Tool accepts no inputs (empty schema)
- Call with no asker fails appropriately
- Unknown employee gets empty array

## Tests to Run

1. `uv run pytest tests/test_module3a.py` - automated verification of all functional requirements
2. `uv run tools_check.py --as E017` - manual check that E017 sees only EXP-0033
3. `uv run tools_check.py --as E012` - manual check that E012 sees only their claims
4. `uv run check.py` - linting and type checking

## What Will Not Be Done

- No changes to `mcp_runtime.py` (already handles passing asker_id in meta)
- No changes to `handler.py` or the agent logic (that's Module 3b)
- No changes to the locked test file `tests/test_module3a.py`
- No changes to data files `expense_claims.csv` or `employees.csv`
- No new API endpoints in the web UI (the tool is not yet wired to the agent)
- No database or caching layer (CSV reading is sufficient for this module)

## Implementation Approach

The new tool follows the same pattern as `search_handbook`:
1. Define an input model (empty in this case, but explicit)
2. Decorate the function with `@mcp.tool()`
3. Write a detailed docstring describing what the tool returns
4. Read the asker_id from `ctx.request_context.meta` using `getattr()`
5. Read the CSV file, filter by employee_id, sort by submitted_on descending
6. Return JSON with all claim fields
7. Log the call at INFO level to stderr

This is a single unit of work: one tool, one file change, fully tested by existing tests.
