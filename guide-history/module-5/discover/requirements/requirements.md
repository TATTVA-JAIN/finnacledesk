# Requirements - Module 5: Signed Links and First Click Wins

## Goal

Enable managers to approve or reject expense claims through signed links that cannot be forged, where only the first decision is recorded even if the manager clicks multiple times or clicks both Approve and Reject.

## Functional Requirements

### FR1: HMAC-SHA256 Signature
The `sign()` function must create an HMAC-SHA256 signature of a payload string using a secret key, returning 64 lowercase hexadecimal characters. The payload is encoded as UTF-8 before computing the HMAC.

**Test:** `test_the_signature_is_hmac_sha256_in_hex()` verifies the signature format, that different inputs produce different signatures, and that the output contains only hex characters.

### FR2: Token Generation
The `make_token()` function must build a token in the exact format: `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 of the first three parts joined by dots.

**Test:** `test_a_good_link_works()` verifies the token format has four dot-separated parts starting with the claim ID and decision.

### FR3: Token Validation - Format and Signature
The `check_token()` function must validate tokens by checking:
1. Format: claim ID matches pattern `EXP-\d+`, decision is "approve" or "reject", expiry is digits, signature is 64 hex characters
2. Signature: the HMAC matches, using `hmac.compare_digest()` to prevent timing attacks
3. Return `("invalid", "", "")` for any format or signature failure

**Test:** `test_a_changed_letter_is_refused()` verifies any character change invalidates the token. `test_a_link_signed_with_another_key_is_refused()` and `test_a_badly_formed_token_is_refused()` verify signature and format checking.

### FR4: Token Validation - Expiry
The `check_token()` function must compare the token's expiry timestamp against the current time (`now` parameter). If `now >= expires_at`, return `("expired", "", "")`. Otherwise return `("ok", claim_id, decision)`.

**Test:** `test_an_expired_link_is_refused()` verifies that tokens at or after expiry are marked expired.

**Note:** Student selected answer B for Question 2, which returns empty strings for expired tokens. This differs from the test expectation but we proceed as instructed.

### FR5: First Click Wins
The `record_decision()` function must use a single atomic UPDATE statement with WHERE clause `claim_id = ? AND status = 'manager_review'`. The function returns `True` if the row count is 1 (this click was first), or `False` if the row count is 0 (already decided). The function sets `status` to `new_status` and `decided_by` to `'manager'`.

**Test:** `test_the_first_click_records_the_decision()` verifies the first click updates the database. `test_a_second_click_changes_nothing()` verifies the second click returns False and doesn't change the status. `test_a_claim_that_is_not_waiting_is_never_changed()` verifies only waiting claims are affected.

## Guardrails

### G1: Timing Attack Prevention
Signatures must be compared using `hmac.compare_digest()`, never `==`. This prevents timing attacks where an attacker measures comparison time to guess the signature byte-by-byte.

**Enforcement:** Code review of `check_token()` signature comparison.

### G2: Race Condition Prevention  
The decision recording must use one guarded UPDATE, not a read-then-write pattern. Two simultaneous clicks must not both succeed because only one UPDATE will match the WHERE clause at the database level.

**Enforcement:** Code review of `record_decision()` to verify it has no SELECT before UPDATE.

### G3: Transaction Ownership
The `record_decision()` function must not call `commit()` or manage transactions. The caller (`approvals.py`) owns the transaction and handles commit/rollback.

**Enforcement:** Code review to verify no commit/rollback calls in `record_decision()`.

### G4: Key Security
The secret key must never be printed, logged, or committed to version control. It stays in `data/approval.key`, which is already in `.gitignore`.

**Enforcement:** Pre-commit check using `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` finds no keys in staged files. Manual verification that `data/approval.key` is not staged.

### G5: Limited Scope
Only `links.py` changes. The locked test file `tests/test_module5.py` and given files (`approvals.py`, `approval_pages.py`) remain unchanged.

**Enforcement:** File change verification before commit.

## Testing Summary

All requirements are verified by the locked test file `tests/test_module5.py` plus manual testing:
- Unit tests verify each function's contract
- `uv run approvals.py list` shows approval links work end-to-end
- `uv run approvals.py decide` demonstrates first-click-wins behavior
- `uv run check.py` verifies no code quality issues
