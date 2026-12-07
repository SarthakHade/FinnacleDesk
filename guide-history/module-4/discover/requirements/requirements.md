# Requirements: decide_claim() - Module 4

## Goal
Implement `decide_claim()` in `claim_rules.py` to evaluate expense claims against three business rules, returning a decision (approved, refused, or manager_review) that cannot be manipulated by AI-generated content. This function is pure Python with no external dependencies, making it testable and trustworthy for financial decisions.

## Functional Requirements

### FR1: Meal Limit Check (FIN-001)
The claim amount must be at or below the meal limit for the employee's grade.

- **Input**: Employee grade ("1", "2", "3", or empty/unknown), claim amount, meal limits from rules dict
- **Logic**: Look up `rules["meal_limit"][grade]`. If grade not found or empty, fail the check. If amount > limit, fail. If amount <= limit, pass.
- **Output**: Check with rule_id "FIN-001", human-readable name, what was compared (amount vs limit for grade), passed True/False
- **Test**: `test_exactly_at_the_meal_limit_passes` (₹2500 for grade 3 passes), `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` (₹2501 fails), `test_the_limit_depends_on_the_grade` (limits differ by grade), `test_no_known_limit_for_the_grade_goes_to_the_manager` (empty grade goes to manager review)

### FR2: Deadline Check (FIN-003)
The expense date must be at most `max_age_days` old (30 calendar days).

- **Input**: Expense date (ISO string YYYY-MM-DD), today's date, max_age_days from rules dict
- **Logic**: Parse expense_date to datetime.date. Calculate age as (today - expense_date).days. If age > max_age_days, fail. If age <= max_age_days, pass.
- **Output**: Check with rule_id "FIN-003", human-readable name, what was compared (expense date age vs deadline), passed True/False
- **Test**: `test_thirty_days_old_passes` (30 days passes), `test_thirty_one_days_old_is_refused_by_fin_003` (31 days refused with FIN-003)

### FR3: Duplicate Check (FIN-008)
The claim must not duplicate an earlier claim from the same employee with the same vendor and expense date.

- **Input**: Claim vendor and expense_date, list of earlier_claims (each with vendor and expense_date)
- **Logic**: Build a set of (normalized_vendor, date) tuples once from earlier_claims. Normalize vendors by converting to lowercase, trimming whitespace, and collapsing internal runs of spaces to one. Check if (normalized vendor, date) exists in the set.
- **Output**: Check with rule_id "FIN-008", human-readable name, what was compared, passed True/False. If duplicate found, the claim is refused with decided_by "FIN-008".
- **Test**: `test_a_duplicate_is_refused_by_fin_008` ("Cafe  Aroma " matches "CAFE AROMA"), `test_same_vendor_on_another_day_is_not_a_duplicate` (different dates are not duplicates)

### FR4: Decision Logic
Combine the three checks to produce the final decision.

- **Rules checked in order**: FIN-001, FIN-003, FIN-008 (this order is verified by tests)
- **Decision priority**:
  - If FIN-008 fails (duplicate): return `{"decision": "refused", "decided_by": "FIN-008", "checks": [...]}`
  - Else if FIN-003 fails (deadline): return `{"decision": "refused", "decided_by": "FIN-003", "checks": [...]}`
  - Else if all three pass: return `{"decision": "approved", "decided_by": "AUTO-001", "checks": [...]}`
  - Else (FIN-001 fails or grade unknown): return `{"decision": "manager_review", "decided_by": "", "checks": [...]}`
- **Test**: `test_a_duplicate_wins_over_the_deadline` (duplicate takes precedence over deadline failure), `test_a_claim_that_passes_all_three_rules_is_approved` (all pass → approved with AUTO-001)

## Guardrails

### G1: Pure Function - No External Dependencies
`decide_claim()` must not call AI models, read files, query databases, or access the system clock. Everything it needs arrives as arguments.

- **Enforcement**: The function signature only accepts claim dict, rules dict, earlier_claims list, and today as a date object. No imports of AI clients, file I/O, or datetime.date.today().
- **Why**: A pure function with explicit inputs is testable in isolation and cannot be manipulated by external state or AI-generated instructions on receipts.
- **Test**: All tests in `test_module4.py` run without keys, files, or database setup. They pass fixed arguments and verify deterministic output.

### G2: Conservative Approval - Unclear Cases Go to Humans
Anything not clearly approved must go to manager_review, never to automatic approval.

- **Enforcement**: 
  - If grade is empty or not in meal_limit dict → manager_review
  - If amount > limit → manager_review  
  - Only if all three checks pass → approved
- **Why**: An AI system must err on the side of caution with money. Ambiguous cases need human judgment.
- **Test**: `test_no_known_limit_for_the_grade_goes_to_the_manager` (unknown grade → manager_review), `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` (over limit → manager_review, not approved)

### G3: Duplicate Check Wins
If a claim is both a duplicate and fails another rule, the duplicate refusal takes precedence.

- **Enforcement**: Check for duplicates after recording all three check results, and prioritize FIN-008 in the decision logic.
- **Why**: Duplicates are a fraud signal and should be flagged clearly, not hidden behind other failures.
- **Test**: `test_a_duplicate_wins_over_the_deadline` (duplicate + deadline failure → decided_by "FIN-008")

### G4: Date Comparison as Dates, Not Strings
Expense dates must be compared as datetime.date objects, not text.

- **Enforcement**: Parse expense_date with `datetime.date.fromisoformat()` before comparison.
- **Why**: String comparison of dates can give wrong results (e.g., "2026-12-09" < "2026-12-1" is False as strings). Date arithmetic is correct and readable.
- **Test**: All date-based tests use proper date objects in the test harness and expect correct arithmetic.

## How Requirements Will Be Tested

1. **Unit tests in `tests/test_module4.py`** (locked, cannot change): 11 tests covering all three rules, edge cases (at-limit, over-limit, 30 vs 31 days), duplicate matching with different capitalization and spacing, precedence, and check structure.

2. **Integration test with ask.py**: File receipt RC-14 as E012, confirm it, and verify it's approved automatically (AUTO-001) by the full claim_decision.py flow including the desk's guardrails.

3. **Lint and format check**: `uv run check.py` must pass (no errors, correct formatting).

4. **Regression tests**: `uv run pytest` must pass all tests from earlier modules, ensuring decide_claim() integrates without breaking existing functionality.
