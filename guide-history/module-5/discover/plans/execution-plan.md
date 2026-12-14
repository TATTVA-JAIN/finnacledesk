# Execution Plan - Module 5

## Files to Change

### 1. `links.py` (modify)
Fill in four functions that implement signed approval links:

**Function 1: `sign(payload: str, key: bytes) -> str`**
- Import `hmac` and `hashlib` modules
- Encode payload as UTF-8
- Compute HMAC-SHA256 with the key
- Return as 64 lowercase hex characters using `.hexdigest()`

**Function 2: `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`**
- Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
- Call `sign(payload, key)` to get the signature
- Return: `f"{payload}.{signature}"`

**Function 3: `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`**
- Split token by dots, expect exactly 4 parts
- Validate format: claim_id matches `EXP-\d+`, decision is "approve" or "reject", expiry is digits, signature is 64 hex chars
- If format invalid: return `("invalid", "", "")`
- Rebuild payload from first three parts and compute expected signature using `sign()`
- Compare signatures using `hmac.compare_digest()` (never `==`)
- If signature mismatch: return `("invalid", "", "")`
- Parse expiry as int, compare with `now`
- If `now >= expiry`: return `("expired", "", "")`
- Otherwise: return `("ok", claim_id, decision)`

**Function 4: `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`**
- Execute UPDATE: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'`
- Parameters: `(new_status, "manager", claim_id)`
- Get row count from cursor
- Return `True` if row count is 1, `False` if row count is 0
- Do not commit (caller owns transaction)

## Order of Implementation

1. Import statements (`hmac`, `hashlib`, `re` for pattern matching)
2. `sign()` - simplest function, foundation for others
3. `make_token()` - uses `sign()`
4. `check_token()` - uses `sign()` for verification
5. `record_decision()` - independent database function

## Tests

### Unit Tests (provided in `tests/test_module5.py`)
- `test_the_signature_is_hmac_sha256_in_hex()` - validates `sign()`
- `test_a_good_link_works()` - validates `make_token()` and `check_token()` happy path
- `test_a_changed_letter_is_refused()` - validates signature verification
- `test_a_link_signed_with_another_key_is_refused()` - validates key sensitivity
- `test_a_badly_formed_token_is_refused()` - validates format checking
- `test_an_expired_link_is_refused()` - validates expiry checking
- `test_the_first_click_records_the_decision()` - validates `record_decision()` first click
- `test_a_second_click_changes_nothing()` - validates first-click-wins behavior
- `test_a_claim_that_is_not_waiting_is_never_changed()` - validates guarded UPDATE

### Integration Tests
- `uv run pytest tests/test_module5.py` - all unit tests pass
- `uv run pytest` - all earlier modules' tests still pass
- `uv run approvals.py list` - shows waiting claim with Approve/Reject links
- `uv run approvals.py decide "<link>"` - first click records, second click reports "already recorded"
- `uv run check.py` - code quality checks pass

## What We Will Not Do

- Change any file other than `links.py`
- Modify the locked test file `tests/test_module5.py`
- Add logging or printing of the secret key
- Implement transaction management in `record_decision()` (caller handles this)
- Add defensive checks beyond what the tests require
- Create additional web pages or CLI commands
