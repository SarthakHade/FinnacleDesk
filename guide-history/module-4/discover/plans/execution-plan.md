# Execution Plan - Module 4

## Files to Change

### 1. `claim_rules.py` - Fill in decide_claim() function
**Change**: Replace the `raise NotImplementedError()` with the implementation of the three-rule decision logic.

**What will be added**:
- Helper function to normalize vendor names (lowercase, trim, collapse spaces)
- Helper function to parse ISO date strings to datetime.date objects
- FIN-001 check: meal limit by grade
- FIN-003 check: 30-day deadline
- FIN-008 check: duplicate detection using a set of (vendor, date) pairs
- Decision logic that combines the three checks and returns the correct structure

**Lines**: Approximately 60-80 lines inside the existing function body.

## Files That Will NOT Change

- `claim_decision.py` - given, already calls decide_claim() correctly
- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py` - given, work as is
- `tests/test_module4.py` - locked, cannot be modified
- All files from earlier modules

## Tests to Write

No new test file needed. The locked tests in `tests/test_module4.py` cover all requirements:
- Edge cases: exactly at limit, one over limit, 30 vs 31 days
- Grade variations: grades 1/2/3, empty grade
- Duplicate matching: case-insensitive, whitespace normalization, same vendor different date
- Decision precedence: duplicate wins over deadline
- Check structure: rule_id, name, checked, passed fields

If time permits after all checks pass, could add `tests/test_module4_extra.py` for additional edge cases like:
- Multiple earlier claims with different vendors
- Vendor with many consecutive spaces
- Leap year date arithmetic (not critical for this module)

## Work Order

1. **Write helper functions** (normalize_vendor, parse to date)
2. **Implement FIN-001 check** (meal limit)
3. **Implement FIN-003 check** (deadline)
4. **Implement FIN-008 check** (duplicates with set lookup)
5. **Implement decision logic** (combine checks, determine decision and decided_by)
6. **Run tests**: `uv run pytest tests/test_module4.py`
7. **Run all tests**: `uv run pytest`
8. **Integration test**: File RC-14 via ask.py as E012
9. **Lint check**: `uv run check.py`
10. **Fix any failures** and retest

## What Will NOT Be Done

- No changes to claim_decision.py's guardrails (AUTO-001 checks for category, order-giving text, limit)
- No new database queries or schema changes
- No UI changes
- No changes to the receipt reading or correction flow
- No configuration file changes
- No deployment or infrastructure changes

This module is focused solely on the pure decision function that applies three business rules to facts.
