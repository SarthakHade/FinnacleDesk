# Requirements: Module 3a - Employee Expense Claims Tool

## Goal

Add a tool to the MCP server that lets an employee see their own expense claims through the AI desk. The tool protects privacy: an employee can never see another employee's claims, regardless of how they phrase their question to the AI.

## Functional Requirements

### FR1: Return only the asker's claims
The tool returns expense claims for the employee who is asking, identified by their employee_id. It reads who is asking from the request's `_meta.asker_id`, which the desk sets based on the authenticated session. The AI model never controls or influences which employee's claims are returned.

**Test:** Call the tool as employee E017; it returns only claim EXP-0033 (which belongs to E017 in the data).

### FR2: Sort claims newest first
Claims are sorted by their submitted_on date in descending order, so the most recently submitted claim appears first in the list.

**Test:** Call the tool as employee E012; claims appear in order [EXP-0031, EXP-0027], which is newest to oldest by submitted_on date.

### FR3: Return complete claim data as JSON
Each claim includes all fields from the CSV: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, and submitted_on. Dates are formatted as YYYY-MM-DD strings. Amounts are numeric values in rupees.

**Test:** The returned claim includes all 8 expected fields, with expense_date in the format "2026-12-07".

### FR4: Accept no inputs
The tool has no parameters. The AI model cannot pass an employee_id or any other argument. This ensures the model has no way to request another employee's claims.

**Test:** The tool's input schema has no properties field, confirming zero inputs are accepted.

### FR5: Handle missing asker gracefully
If a call arrives with no asker_id in the request meta, the tool raises an error with the message "No asker_id found in request meta".

**Test:** Call the tool without setting asker_id in _meta; the call fails with isError=true and the error message mentions "asker".

### FR6: Handle unknown employees
If the asker_id is set but that employee has no claims in the data file, the tool returns an empty JSON array.

**Test:** Call the tool as employee E999 (who is not in the data); it returns an empty array [].

## Guardrails

**G1: Who is asking comes from the system, never from the AI model**

The tool reads the asker from `ctx.request_context.meta.asker_id` using `getattr()`. The model writes the tool's arguments, but those arguments are empty: an empty Pydantic BaseModel with no fields validates the input. This architecture ensures the model cannot specify which employee's claims to fetch.

**Code enforcement:** The function signature accepts only `ctx: Context` after the Pydantic validation. The asker is read with `getattr(ctx.request_context.meta, "asker_id", None)`.

**G2: One employee never sees another's claims**

The tool filters expense_claims.csv to rows where employee_id matches the asker_id. No conditional logic or model prompt can bypass this filter.

**Code enforcement:** The list comprehension or filter that reads the CSV includes `if row["employee_id"] == asker_id`.

**G3: The MCP protocol is not broken**

The MCP server communicates over standard output using JSON-RPC. Any print() or uncontrolled output to stdout breaks the connection.

**Code enforcement:** Logging uses `logger.error()` or `logger.info()`, which write to stderr. No print() statements are added.

## How requirements will be tested

1. **Automated tests:** `uv run pytest tests/test_module3a.py` covers FR1-FR6 with 7 test cases.
2. **Manual tool checks:** `uv run tools_check.py --as E017` and `--as E012` confirm the correct claims are returned as JSON.
3. **Code quality:** `uv run check.py` runs linters and type checks to catch errors before runtime.
