# Code Generation Plan: Module 3a

## Steps

### 1. Define the input model
- [x] Create `GetMyExpenseClaimsInput` class inheriting from `BaseModel`
- [x] Leave the class body empty (no fields) with only a docstring
- [x] Add docstring: "The checked input of get_my_expense_claims. This tool takes no inputs."

**Why:** An explicit Pydantic model, even empty, makes the design intent clear and ensures validation runs. The model prevents the AI from passing any arguments.

### 2. Create a helper function to read claims
- [x] Define function `_read_expense_claims(asker_id: str) -> list[dict]`
- [x] Use `Path(__file__).parent.parent / "data" / "expense_claims.csv"` to locate the CSV file
- [x] Open the CSV with `csv.DictReader`
- [x] Filter rows where `row["employee_id"] == asker_id`
- [x] Sort filtered claims by `row["submitted_on"]` in descending order (newest first)
- [x] Return the list of claim dictionaries

**Why:** Separating data reading into a helper keeps the tool function focused on MCP protocol concerns. The helper does the work: filter by employee and sort by date.

### 3. Write the tool function
- [x] Add `@mcp.tool()` decorator
- [x] Define function signature: `get_my_expense_claims(ctx: Context) -> str:`
- [x] Write comprehensive docstring for the AI model describing:
  - What the tool does
  - That it takes no input
  - What it returns: JSON array of claim objects
  - Each field name and format (expense_date and submitted_on as YYYY-MM-DD, amount in rupees)

**Why:** The docstring is what the AI model sees when deciding whether to call the tool. It must be complete and precise.

### 4. Implement tool function body
- [x] Read asker_id: `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Check if asker_id is None, raise ValueError with message "No asker_id found in request meta"
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`
- [x] Call the helper: `claims = _read_expense_claims(asker_id)`
- [x] Return JSON: `return json.dumps(claims, ensure_ascii=False)`

**Why:** This follows the exact pattern from search_handbook. Using getattr() with a default of None lets us detect missing asker and raise a clear error. Logging to stderr at INFO level matches the existing tool.

### 5. Verify the implementation
- [x] Confirm no print() statements are added (MCP uses stdout)
- [x] Confirm logger is used for all logging (writes to stderr)
- [x] Confirm the Pydantic model has no fields
- [x] Confirm getattr() reads from ctx.request_context.meta, not ctx.request_context itself

**Why:** These are the guardrails that protect the MCP connection and ensure security. Breaking stdout breaks the tool; accepting inputs breaks privacy.
