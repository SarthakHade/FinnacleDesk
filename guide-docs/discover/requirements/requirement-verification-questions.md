# Requirement Verification Questions - Module 4

## Question 1: Check precedence when multiple rules fail
If a claim is both a duplicate (FIN-008) and past the deadline (FIN-003), which refusal reason should decide_claim() return?

**Options:**
- A. FIN-008 (duplicate) - because duplicates are checked last in the order
- B. FIN-003 (deadline) - because it was checked first
- C. Either one is acceptable
- **D. FIN-008 (duplicate) - because the test `test_a_duplicate_wins_over_the_deadline` expects it** ✓

**Recommended:** D. The locked test explicitly checks that duplicates take precedence over deadline failures.

[Answer]:D

---

## Question 2: Vendor normalization details
When comparing vendors for duplicates, "Cafe  Aroma " (two spaces, trailing space) should match "CAFE AROMA". Should we also handle other unicode variations like different dash types or accented characters?

**Options:**
- **A. No - only normalize capitals and collapse/trim whitespace as specified** ✓
- B. Yes - also normalize unicode characters (remove accents, normalize dashes)
- C. Yes - use fuzzy matching to catch typos
- D. Other (please describe)

**Recommended:** A. The requirement says "ignoring capitals and extra spaces" - nothing more. Keep it simple and testable.

[Answer]:A

---

## Question 3: Date comparison boundary
For the 30-day deadline, if today is 2026-12-09 and the expense is 2026-11-09, that's exactly 30 days. The test says "30 days passes, 31 fails". Should we calculate the age as (today - expense_date).days?

**Options:**
- **A. Yes - use (today - expense_date).days and pass if <= 30** ✓
- B. No - use a different calculation method
- C. Need to account for business days only
- D. Other (please describe)

**Recommended:** A. Standard date arithmetic in Python. The test `test_thirty_days_old_passes` confirms 30 is the boundary.

[Answer]:A

---

## Question 4: Empty or missing grade handling
If an employee's grade is an empty string or not in the meal_limit dictionary, what should decide_claim() return?

**Options:**
- A. Refuse the claim with FIN-001
- **B. Send to manager_review with decided_by="" because "anything not clearly fine" goes to review** ✓
- C. Use a default limit like grade 1
- D. Other (please describe)

**Recommended:** B. The test `test_no_known_limit_for_the_grade_goes_to_the_manager` and the docstring both say unclear cases go to manager review, never to approval.

[Answer]:B

---

## Question 5: Checks structure
Each check in the returned checks list must include rule_id, name, checked, and passed. What should the "name" field contain?

**Options:**
- **A. A human-readable description of what the rule checks (e.g., "Meal limit for grade")** ✓
- B. Just the rule ID repeated
- C. The parameter name from the rules dictionary
- D. Other (please describe)

**Recommended:** A. The test `test_each_check_says_what_was_compared` verifies that "checked" is meaningful, and name should be human-readable for the desk UI.

[Answer]:A

---

## Assumptions

1. **Date strings are always valid ISO format (YYYY-MM-DD)**: The docstring specifies this format, and claim_decision.py enforces it. No need to validate or handle parse errors inside decide_claim().

2. **Amount is always a valid number**: The function signature shows amount as a number in the dict, and claim_decision.py converts it with float(). No need to handle non-numeric amounts.

3. **The rules dict is always well-formed**: It will always have the structure `{"meal_limit": {"1": float, "2": float, "3": float}, "max_age_days": int}` as shown in the tests.

4. **earlier_claims list items always have vendor and expense_date keys**: These are required fields from claims_store.py's get_claims_for() function.

5. **The three checks are always returned in order FIN-001, FIN-003, FIN-008**: The test `test_a_claim_that_passes_all_three_rules_is_approved` explicitly checks this order with `[c["rule_id"] for c in result["checks"]] == ["FIN-001", "FIN-003", "FIN-008"]`.
