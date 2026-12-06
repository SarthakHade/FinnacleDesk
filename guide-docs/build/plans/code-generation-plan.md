# Code Generation Plan - Module 4

## Steps

- [x] **Step 1**: Write helper function `_normalize_vendor(vendor: str) -> str` that converts to lowercase, strips leading/trailing whitespace, and collapses internal runs of whitespace to single spaces using `re.sub(r"\s+", " ", vendor.strip()).lower()`

- [x] **Step 2**: Build the duplicate detection set at the start of decide_claim(): iterate through earlier_claims, normalize each vendor, parse each expense_date to datetime.date, and add (normalized_vendor, date) tuples to a set

- [x] **Step 3**: Implement FIN-001 check - look up grade in rules["meal_limit"], compare claim["amount"] to the limit, record check with rule_id "FIN-001", name "Meal limit for grade", checked field showing "₹{amount} against limit ₹{limit} for grade {grade}", and passed True if amount <= limit and grade exists in dict

- [x] **Step 4**: Implement FIN-003 check - parse claim["expense_date"] to datetime.date using date.fromisoformat(), calculate age as (today - expense_date).days, compare to rules["max_age_days"], record check with rule_id "FIN-003", name "Expense within deadline", checked field showing "{age} days old against {max_age_days} day limit", and passed True if age <= max_age_days

- [x] **Step 5**: Implement FIN-008 check - normalize claim vendor, parse claim expense_date, check if (normalized_vendor, date) tuple exists in the duplicate set built in step 2, record check with rule_id "FIN-008", name "No duplicate claim", checked field showing vendor and date compared, and passed True if not in set

- [x] **Step 6**: Implement decision logic - examine the three checks to determine decision and decided_by:
  - If FIN-008 passed is False: decision = "refused", decided_by = "FIN-008"
  - Else if FIN-003 passed is False: decision = "refused", decided_by = "FIN-003"
  - Else if FIN-001 passed is False OR grade not in meal_limit dict: decision = "manager_review", decided_by = ""
  - Else (all three passed): decision = "approved", decided_by = "AUTO-001"

- [x] **Step 7**: Build and return the result dict with keys: "decision", "decided_by", "checks" (list of three check dicts in order FIN-001, FIN-003, FIN-008)

- [x] **Step 8**: Run `uv run pytest tests/test_module4.py -v` and verify all 11 tests pass

- [x] **Step 9**: Run `uv run pytest` and verify all tests including earlier modules pass

- [x] **Step 10**: Run `uv run check.py` and verify no lint or format errors

- [x] **Step 11**: Integration test - run `uv run ask.py --receipt receipts/RC-14.png --as E012` to file the receipt, then `uv run ask.py "Yes, file it" --as E012` to confirm, and verify output shows "Approved automatically (AUTO-001)"

## Checklist Verification Before Stopping

From `checklists/module-4.md` Code generation plan section:

- [ ] **Must** Duplicates are found with a set (or dict) of (vendor, date) pairs built once from earlier_claims, with vendors compared ignoring capitals and extra spaces.
  - **Covered by**: Steps 1 and 2

- [ ] **Must** Dates are compared as dates (datetime.date), not as text.
  - **Covered by**: Steps 2, 4, and 5 all use date.fromisoformat()

- [ ] **Must** Each check records rule_id, name, what was compared, and passed.
  - **Covered by**: Steps 3, 4, and 5 each record all four fields
