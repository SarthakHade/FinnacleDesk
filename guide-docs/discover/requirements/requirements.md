# Requirements: Module 5 - Signed Links and "First Click Wins"

## Goal

Implement four functions in `links.py` that enable managers to approve or reject expense claims through secure, signed links. Each link can be used exactly once, preventing double-decisions even under concurrent access.

## Functional Requirements

### FR-1: Create signed tokens
**Function:** `sign(payload: str, key: bytes) -> str`

Create an HMAC-SHA256 signature of the payload using the secret key, returned as 64 lowercase hexadecimal characters.

**How it's tested:** The test `test_the_signature_is_hmac_sha256_in_hex` checks that the signature for "EXP-0035.approve.1800172800" with a known key produces the expected hex string, that different inputs or keys produce different signatures, and that all characters are valid hex digits.

---

### FR-2: Build approval/rejection tokens
**Function:** `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`

Construct a token in the format `claim_id.decision.expires_at.signature` where the signature covers the first three parts.

**How it's tested:** The test `test_a_good_link_works` verifies that the token starts with "EXP-0035.approve." and has exactly three dots, and that checking it returns `("ok", "EXP-0035", "approve")`.

---

### FR-3: Validate tokens
**Function:** `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`

Verify a token's format, signature, and expiry. Return `(outcome, claim_id, decision)` where outcome is:
- `"invalid"` if the token format is wrong (claim_id not matching `EXP-\d+`, decision not "approve" or "reject", expiry not 1-12 digits, signature not 64 hex chars), if the signature doesn't match, or if the token is empty
- `"expired"` if `now >= expires_at` (boundary is inclusive)
- `"ok"` if the token is valid and not expired

For "invalid", return `("", "")` for claim_id and decision. For "expired", return the actual claim_id and decision so the system can show what expired.

**How it's tested:** 
- `test_a_changed_letter_is_refused`: Any character change in the claim, decision, expiry, or signature makes the token invalid.
- `test_a_link_signed_with_another_key_is_refused`: Wrong signing key returns invalid.
- `test_a_badly_formed_token_is_refused`: Empty string and malformed tokens return invalid with empty claim_id and decision.
- `test_an_expired_link_is_refused`: Token with expiry < now or expiry == now both return expired with the claim_id and decision filled in.

---

### FR-4: Record the first decision only
**Function:** `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`

Update the claim's status to `new_status` and set `decided_by` to "manager", but only if the claim's current status is "manager_review". Return True if this was the first click (row was updated), False if someone already decided (no rows matched).

**How it's tested:**
- `test_the_first_click_records_the_decision`: Returns True and updates both status and decided_by.
- `test_a_second_click_changes_nothing`: Returns False and leaves the database unchanged.
- `test_a_claim_that_is_not_waiting_is_never_changed`: Returns False for claims not in "manager_review" status.

---

## Security Guardrails

### SG-1: Prevent token forgery
The HMAC-SHA256 signature is a cryptographic hash that proves the token was created by someone holding the secret key. Changing any character in the claim_id, decision, or expiry produces a different signature. Without the key, an attacker cannot create a valid signature.

**Enforced by:** The `sign()` function uses Python's `hmac` module with the secret key. The `check_token()` function recomputes the signature and compares it with `hmac.compare_digest()`, which takes constant time regardless of how many characters match, preventing timing attacks that could leak signature information.

### SG-2: Prevent replay attacks after expiry
Each token has an expiry timestamp. Once that time passes, the token cannot be used even if the signature is valid.

**Enforced by:** The `check_token()` function compares `now >= expires_at` and returns "expired" for tokens at or past their expiry. The calling code in `approvals.py` refuses expired tokens before attempting to record any decision.

### SG-3: Ensure only the first decision counts
If a manager clicks Approve and then immediately clicks Reject (or clicks the same button twice), only the first click should change the database. Reading the status and then writing it separately would create a race condition where two concurrent clicks could both see "manager_review" and both write.

**Enforced by:** The `record_decision()` function uses a single UPDATE statement with a WHERE clause that includes `status = 'manager_review'`. The database processes this atomically: at most one UPDATE will find a matching row. The function returns the row count (0 or 1), telling the caller whether this click was first. The caller in `approvals.py` wraps this in a transaction with `BEGIN IMMEDIATE` for extra safety.

### SG-4: Protect the secret key
The signing key never appears in logs, error messages, or commits to version control.

**Enforced by:** The key lives only in `data/approval.key` (which is in `.gitignore`), is loaded by `approvals.py`, and is passed directly to our functions without printing. Our functions accept it as a parameter and use it only for HMAC operations, never storing or printing it.

---

## Out of Scope

- Key rotation: the secret key is generated once and never changes
- Link revocation: once issued, a link remains valid until its expiry
- Audit logging of failed attempts: we return error codes but don't log them
- Rate limiting or brute-force protection for invalid tokens
