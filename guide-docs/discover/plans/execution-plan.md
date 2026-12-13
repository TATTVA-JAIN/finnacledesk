# Module 4: Execution Plan

## Files to Change

### 1. `claim_rules.py` (modify)
Fill in the `decide_claim()` function with the three rule checks and decision logic.

**Current state:** Empty function body with `raise NotImplementedError`

**Changes needed:**
- Parse expense_date string to datetime.date
- Helper function to normalize vendor names (lowercase, collapse spaces)
- Build duplicate set from earlier_claims
- Check FIN-001: meal limit for grade
- Check FIN-003: deadline (today - expense_date <= 30 days)
- Check FIN-008: duplicate lookup
- Determine final decision based on which checks passed/failed
- Return result dict with decision, decided_by, and checks list

## Tests to Run

### Unit tests
1. **`uv run pytest tests/test_module4.py -v`** - All 11 module tests must pass
2. **`uv run pytest -v`** - All tests including earlier modules must pass

### Integration test  
3. **File a claim through the full flow:**
   - `uv run ask.py --receipt receipts/RC-14.png --as E012` (read receipt)
   - `uv run ask.py "Yes, file it" --as E012` (file it)
   - Expected output: "Approved automatically (AUTO-001)"

### Code quality
4. **`uv run check.py`** - All linting and format checks must pass

## What We Will NOT Do

- ❌ Modify `claim_decision.py` - it's given and already calls our function correctly
- ❌ Modify `tests/test_module4.py` - it's locked
- ❌ Modify the database schema or `claims_store.py` - storage layer is complete
- ❌ Add AI calls or file reading inside `decide_claim()` - must stay pure
- ❌ Change the function signature or return structure - contract is fixed
- ❌ Add extra features like email notifications or logging - out of scope

## Work Breakdown

This is one unit of work:
- Implement `decide_claim()` with all three rule checks
- Run all four test categories above
- Fix any failures until everything passes

**Estimated changes:** ~60-80 lines of code in one function.
