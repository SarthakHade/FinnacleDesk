# Requirement Verification Questions - Module 5

## Question 1: Token validation strictness
When checking a token's format, should we validate that the claim_id matches the pattern `EXP-\d+` (like EXP-0035)?

**Options:**
- A. Yes, validate the claim_id pattern strictly (matches test expectations)
- B. No, accept any non-empty string as claim_id
- C. Validate that it starts with "EXP-" but allow any suffix
- D. Other (please describe)

**Recommended:** A
**Reason:** The test file and token pattern in `approvals.py` (line 29) show the claim_id format is `EXP-\d+`, so the validation should enforce this.

[Answer]:A

---

## Question 2: Decision validation
Should we validate that the decision is exactly "approve" or "reject", or accept any string?

**Options:**
- A. Strictly validate: only "approve" or "reject" are valid
- B. Accept any non-empty string
- C. Accept approve/reject but also allow approved/rejected
- D. Other (please describe)

**Recommended:** A
**Reason:** The test file and approvals.py DECISIONS dict (line 32) show only "approve" and "reject" are valid decision values.

[Answer]:A

---

## Question 3: Expiry timestamp validation
Should we validate that the expiry timestamp is a reasonable integer (e.g., 1-12 digits)?

**Options:**
- A. Yes, validate it's 1-12 digits as shown in TOKEN_PATTERN
- B. No, accept any integer format
- C. Validate it's a positive integer only
- D. Other (please describe)

**Recommended:** A
**Reason:** The TOKEN_PATTERN in approvals.py (line 29) explicitly shows `\d{1,12}` for the expiry field.

[Answer]:A

---

## Question 4: Expiry boundary condition
When checking if a token is expired, should a token whose expiry equals the current time be considered expired?

**Options:**
- A. Yes, `now >= expires_at` means expired (test expects this)
- B. No, only `now > expires_at` means expired
- C. Add a small grace period (e.g., 1 second)
- D. Other (please describe)

**Recommended:** A
**Reason:** The test `test_an_expired_link_is_refused` checks that `NOW` exactly equals expiry and expects "expired", showing the boundary is inclusive.

[Answer]:A

---

## Question 5: Whitespace handling in tokens
Should we trim whitespace from tokens before processing?

**Options:**
- A. Yes, strip leading/trailing whitespace (approvals.py does this)
- B. No, reject tokens with any whitespace
- C. Remove all whitespace from anywhere in the token
- D. Other (please describe)

**Recommended:** A
**Reason:** The `check_token` function in approvals.py (line 108) calls `(token or "").strip()` before processing.

[Answer]:A

---

## Question 6: Empty or None token handling
How should we handle empty strings or None values passed as tokens?

**Options:**
- A. Return ("invalid", "", "") for any empty/None token
- B. Raise an exception
- C. Return a specific error code like "missing"
- D. Other (please describe)

**Recommended:** A
**Reason:** The test `test_a_badly_formed_token_is_refused` includes empty string "" and expects ("invalid", "", ""), and approvals.py uses `(token or "").strip()`.

[Answer]:A

---

## Assumptions

1. **HMAC encoding**: The payload for HMAC will be encoded as UTF-8 bytes before signing, and the signature will be output as lowercase hexadecimal (64 characters).

2. **Transaction management**: The `record_decision()` function will not call `conn.commit()` or `conn.rollback()` - the caller (`approvals.py`) manages the transaction boundaries.

3. **UPDATE row count**: SQLite's `cursor.rowcount` will reliably return 1 if a row was updated, 0 if no row matched the WHERE clause.

4. **Signature comparison**: We'll use `hmac.compare_digest()` for all signature comparisons to prevent timing attacks.

5. **Status field**: The "manager_review" status is the exact string we check in the WHERE clause, and the new_status parameter contains the final status ("approved" or "rejected").

6. **Database schema**: The claims table has columns `claim_id`, `status`, and `decided_by` as shown in the test database setup.
