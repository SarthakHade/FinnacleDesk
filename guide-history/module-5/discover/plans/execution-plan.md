# Execution Plan: Module 5 - Signed Links and "First Click Wins"

## Files to Change

### 1. `links.py` (modify)
Implement the four functions with their complete logic:

- **`sign(payload, key)`**: Use `hmac.new()` with `hashlib.sha256`, encode payload as UTF-8, return `.hexdigest()`
- **`make_token(claim_id, decision, expires_at, key)`**: Build the three-part string, call `sign()`, join all four parts with dots
- **`check_token(token, key, now)`**: Parse and validate format with regex, verify signature with `hmac.compare_digest()`, check expiry, return appropriate tuple
- **`record_decision(conn, claim_id, new_status)`**: Execute UPDATE with WHERE clause for claim_id and status='manager_review', return `cursor.rowcount == 1`

## Tests to Write

No new test files. The module uses the locked test file `tests/test_module5.py` which is already complete and must not be changed.

## Order of Implementation

1. **Implement `sign()`** - The foundation function used by the others
2. **Implement `make_token()`** - Uses `sign()` to build tokens
3. **Implement `check_token()`** - Validates tokens, uses `sign()` to verify signatures
4. **Implement `record_decision()`** - Database logic, independent of the token functions
5. **Run `uv run pytest tests/test_module5.py`** - Verify all function implementations
6. **Run `uv run pytest`** - Ensure no regressions in earlier modules
7. **Test with terminal commands** - Use `approvals.py list` and `approvals.py decide` to verify integration

## What We Will Not Do

- Modify `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (given files)
- Add logging or print statements in `links.py` (key security)
- Create new test files (the locked tests are sufficient)
- Implement key rotation, link revocation, or audit logging (out of scope)
- Add any web endpoints or UI changes (approval pages already exist)
- Modify database schema or add new tables (uses existing claims table)
