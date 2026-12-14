# Requirement Verification Questions - Module 5

## Question 1: Token validation order
When checking a token, should we validate the signature first or check the token format first?

**A.** Check format first (claim ID pattern, decision value, digit count), then validate signature only if format is good
**B.** Validate signature first, then check format details
**C.** Check everything simultaneously
**D.** Other (please describe)

**Recommended:** A - Check format first. This is more efficient (avoids expensive HMAC computation on garbage input) and standard security practice (fail fast on obviously malformed input).

[Answer]:A

---

## Question 2: Expired token handling
When a token is expired but has a valid signature, what should we return?

**A.** Return ("expired", claim_id, decision) - reveal the claim and decision from an expired link
**B.** Return ("expired", "", "") - treat it like invalid, hide all information
**C.** Return ("expired", claim_id, "") - reveal claim but hide decision
**D.** Other (please describe)

**Recommended:** A - The test file shows `check_token(token, KEY, NOW) == ("expired", "EXP-0035", "reject")`, so we return all three fields even when expired.

[Answer]:A

---

## Question 3: Claim ID pattern validation
The token format requires claim IDs to "look like EXP-0035". How strict should this be?

**A.** Must match pattern `EXP-\d+` (EXP- followed by one or more digits)
**B.** Any non-empty string is acceptable as a claim ID
**C.** Must match `EXP-\d{4}` (exactly 4 digits)
**D.** Other (please describe)

**Recommended:** A - The docstring says "claim IDs look like EXP-0035" and the test uses that pattern. Using `EXP-\d+` matches the examples and is flexible for different ID lengths.

[Answer]:A

---

## Question 4: Record decision implementation
For the guarded UPDATE, should we also check that decided_by is empty or only check the status?

**A.** Only check status = 'manager_review' in WHERE clause (as stated in rules)
**B.** Also check that decided_by = '' to be extra safe
**C.** Check both status and that decided_at is empty
**D.** Other (please describe)

**Recommended:** A - The rules explicitly state the WHERE clause should include `status = 'manager_review'`. The status field is the single source of truth for whether a decision has been made.

[Answer]:A

---

## Question 5: Error handling in record_decision
If the UPDATE fails for any reason (database error, constraint violation), should record_decision handle it?

**A.** Let any exception propagate - approvals.py will handle rollback
**B.** Catch exceptions and return False
**C.** Catch specific SQLite errors only
**D.** Other (please describe)

**Recommended:** A - The docstring says "Don't commit: approvals.py runs this inside its own transaction." The calling code has a try/except that rolls back on any exception, so we should let errors propagate.

[Answer]:A

---

## Assumptions

1. **HMAC encoding**: The payload string should be encoded as UTF-8 before computing the HMAC (standard practice for text-to-bytes conversion)

2. **Signature comparison**: Using `hmac.compare_digest()` protects against timing attacks where an attacker measures how long comparison takes to guess the signature byte-by-byte

3. **Atomic operation**: The guarded UPDATE with WHERE status = 'manager_review' is atomic at the database level, so if two requests arrive at exactly the same moment, only one will match the WHERE clause

4. **No validation of claim existence**: `record_decision()` doesn't need to check if the claim exists - the foreign key constraint and WHERE clause handle this

5. **Case sensitivity**: Decision values "approve" and "reject" are lowercase as shown in the tests and DECISIONS dict in approvals.py
