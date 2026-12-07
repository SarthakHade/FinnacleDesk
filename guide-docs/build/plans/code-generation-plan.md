# Code Generation Plan: Module 5 - Signed Links and "First Click Wins"

## Implementation Steps

### Step 1: Import required modules in `links.py`
- [x] Add `import hmac` at the top of the file
- [x] Add `import hashlib` at the top of the file
- [x] Add `import re` at the top of the file for token pattern matching

### Step 2: Implement `sign(payload: str, key: bytes) -> str`
- [x] Create HMAC object with `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Return the hexadecimal digest: `return h.hexdigest()`
- [x] Verify the output is 64 lowercase hex characters

### Step 3: Implement `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`
- [x] Build the payload: `payload = f"{claim_id}.{decision}.{expires_at}"`
- [x] Generate the signature by calling `sign(payload, key)`
- [x] Return the complete token: `return f"{payload}.{signature}"`

### Step 4: Implement `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`
- [x] Handle empty/None tokens: strip whitespace, return `("invalid", "", "")` if empty
- [x] Define regex pattern: `^(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})$`
- [x] Match token against pattern, return `("invalid", "", "")` if no match
- [x] Extract claim_id, decision, expires_at, and signature from match groups
- [x] Recompute expected signature by calling `sign(f"{claim_id}.{decision}.{expires_at}", key)`
- [x] Compare signatures using `hmac.compare_digest(signature, expected_signature)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Convert expires_at string to int and check if `now >= expires_at`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

### Step 5: Implement `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`
- [x] Execute UPDATE query: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?`
- [x] Parameters: `(new_status, "manager", claim_id, "manager_review")`
- [x] Get the row count from the cursor
- [x] Return `True` if rowcount is 1 (first click), `False` otherwise (0 rows updated)
- [x] Do NOT call `conn.commit()` (caller manages transaction)

### Step 6: Run unit tests
- [x] Execute `uv run pytest tests/test_module5.py -v` to verify all functions
- [x] Confirm all 8 tests pass

### Step 7: Run full test suite
- [x] Execute `uv run pytest` to ensure no regressions in earlier modules
- [x] Confirm all tests pass

### Step 8: Run integration tests
- [x] Execute `uv run approvals.py list` to check if RC-10 is waiting (or file it if needed)
- [x] Copy an Approve link from the output
- [x] Execute `uv run approvals.py decide "<approve link>"` and verify "Decision recorded: approved"
- [x] Execute the same command again and verify "Decision already recorded"

### Step 9: Run code quality checks
- [x] Execute `uv run check.py` and verify all checks pass
