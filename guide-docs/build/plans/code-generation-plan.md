# Code Generation Plan - Module 5

## Step 1: Add import statements
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` 
- [x] Add `import re` for pattern matching

## Step 2: Implement `sign()` function
- [x] Remove the `raise NotImplementedError` line
- [x] Encode payload as UTF-8: `payload.encode('utf-8')`
- [x] Create HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hexdigest: `.hexdigest()` which gives 64 lowercase hex characters

## Step 3: Implement `make_token()` function
- [x] Remove the `raise NotImplementedError` line
- [x] Build payload string: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get signature
- [x] Return token: `f"{payload}.{signature}"`

## Step 4: Implement `check_token()` function - Part A (Format validation)
- [x] Remove the `raise NotImplementedError` line
- [x] Split token by dots: `parts = token.split(".")`
- [x] Check for exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Extract: `claim_id, decision, expiry_str, provided_sig = parts`
- [x] Validate claim_id matches pattern `EXP-\d+` using `re.match(r'^EXP-\d+$', claim_id)`
- [x] Validate decision is "approve" or "reject"
- [x] Validate expiry_str is all digits using `.isdigit()`
- [x] Validate provided_sig is 64 hex characters using `len() == 64` and `all(c in '0123456789abcdef' for c in provided_sig)`
- [x] If any validation fails, return `("invalid", "", "")`

## Step 5: Implement `check_token()` function - Part B (Signature verification)
- [x] Build payload from first three parts: `payload = f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute expected signature: `expected_sig = sign(payload, key)`
- [x] Compare using `hmac.compare_digest(provided_sig, expected_sig)` (never use `==`)
- [x] If signatures don't match, return `("invalid", "", "")`

## Step 6: Implement `check_token()` function - Part C (Expiry check)
- [x] Parse expiry: `expiry = int(expiry_str)`
- [x] Check if expired: `if now >= expiry:`
- [x] If expired, return `("expired", "", "")`
- [x] Otherwise return `("ok", claim_id, decision)`

## Step 7: Implement `record_decision()` function
- [x] Remove the `raise NotImplementedError` line
- [x] Write SQL: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'`
- [x] Execute with parameters: `(new_status, "manager", claim_id)`
- [x] Get the cursor result from execute
- [x] Check row count: `cursor.rowcount`
- [x] Return `True` if `rowcount == 1`, else return `False`
- [x] Do NOT call `commit()` or manage transactions

## Step 8: Run unit tests
- [x] Execute: `uv run pytest tests/test_module5.py -v`
- [x] Verify all 9 tests pass
- [x] If any test fails, debug and fix before continuing

## Step 9: Run all tests
- [x] Execute: `uv run pytest`
- [x] Verify all tests pass, including earlier modules
- [x] If any test fails, investigate and fix

## Step 10: Run integration tests
- [x] Execute: `uv run approvals.py list`
- [x] Verify a waiting claim is shown with Approve and Reject links (or file RC-10 as E013 if needed)
- [x] Copy one of the approval links from the output
- [x] Execute: `uv run approvals.py decide "<approval-link>"`
- [x] Verify output: "Decision recorded: approved"
- [x] Execute the same command again
- [x] Verify output: "Decision already recorded"

## Step 11: Run code quality checks
- [x] Execute: `uv run check.py`
- [x] Verify all checks pass
- [x] Fix any issues found

## Step 12: Write test report
- [x] Document test results with actual output quotes
- [x] Confirm all success criteria met
- [x] Ready for student review
