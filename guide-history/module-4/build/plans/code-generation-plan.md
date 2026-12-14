# Module 4: Code Generation Plan

## Implementation Steps

### Step 1: Add helper function to normalize vendor names
- [x] Create `_normalize_vendor(vendor: str) -> str` function
- [x] Convert to lowercase with `.lower()`
- [x] Use regex or `.split()` + `" ".join()` to collapse multiple spaces to one
- [x] Strip leading/trailing spaces with `.strip()`

**Why:** Vendor comparison must ignore case and extra spaces. Having a separate function makes the logic testable and reusable.

### Step 2: Parse the expense date to datetime.date
- [x] Import `datetime` module at the top (already imported)
- [x] Convert `claim["expense_date"]` from string to `date` object using `date.fromisoformat()`
- [x] Store in a variable for comparison with `today`

**Why:** The requirement says "compare dates as dates, never as text". ISO format strings can be parsed directly.

### Step 3: Build the duplicate detection set
- [x] Create empty set to hold `(normalized_vendor, expense_date)` tuples
- [x] Loop through `earlier_claims`
- [x] For each claim, normalize its vendor and add tuple to set
- [x] Store set in a variable before checks begin

**Why:** Building once gives O(1) lookup performance. The set contains tuples because we need BOTH vendor AND date to match.

### Step 4: Check FIN-001 (meal limit)
- [x] Get the limit for `claim["grade"]` from `rules["meal_limit"]`
- [x] Check if `claim["amount"] <= limit`
- [x] Handle missing grade (not in dict) → passes = False
- [x] Create check dict with rule_id="FIN-001", name="Meal limit", checked string, passed boolean
- [x] Append to checks list

**Why:** First rule. The "checked" string should show amount, limit, and grade for debugging.

### Step 5: Check FIN-003 (30-day deadline)
- [x] Calculate age: `(today - expense_date).days`
- [x] Check if `age <= rules["max_age_days"]`
- [x] Create check dict with rule_id="FIN-003", name="30-day deadline", checked string, passed boolean
- [x] Append to checks list

**Why:** Second rule. Using `.days` on a timedelta gives us the integer day count for comparison.

### Step 6: Check FIN-008 (duplicate)
- [x] Normalize the claim's vendor
- [x] Create tuple `(normalized_vendor, claim["expense_date"])`
- [x] Check if tuple is in the duplicate set: `tuple in duplicate_set`
- [x] Create check dict with rule_id="FIN-008", name="No duplicate", checked string, passed boolean
- [x] Append to checks list

**Why:** Third rule. This is the O(1) set lookup we built the set for.

### Step 7: Determine the final decision
- [x] If FIN-008 failed (duplicate): return refused with decided_by="FIN-008"
- [x] Else if FIN-003 failed (deadline): return refused with decided_by="FIN-003"
- [x] Else if FIN-001 failed OR grade not in rules: return manager_review with decided_by=""
- [x] Else all passed: return approved with decided_by="AUTO-001"
- [x] Build and return the result dict: `{"decision": ..., "decided_by": ..., "checks": [...]}`

**Why:** This order implements "duplicates win over deadlines". Anything not clearly approved goes to manager review.

### Step 8: Remove the NotImplementedError
- [x] Delete the `raise NotImplementedError(...)` line
- [x] Verify the function returns the dict structure the docstring promises

**Why:** The placeholder must go. The function signature and docstring stay as the contract.

## Verification After Implementation

- [x] Run `uv run pytest tests/test_module4.py -v` → all 11 tests pass
- [x] Run `uv run pytest -v` → all tests including earlier modules pass
- [x] Run integration test with RC-14 → "Approved automatically (AUTO-001)"
- [x] Run `uv run check.py` → all checks pass

## Technical Notes

**Date parsing:** `date.fromisoformat("2026-12-07")` returns `date(2026, 12, 7)`. Works for all ISO format strings.

**Timedelta:** Subtracting two date objects gives a `timedelta`. Use `.days` to get the integer day count.

**Set lookup:** `(x, y) in my_set` is O(1). List lookup `item in my_list` is O(n).

**Dict.get() with default:** `rules["meal_limit"].get(grade)` returns None if grade not found, which we can check for.

**String formatting for "checked":** Use f-strings to build readable descriptions: `f"{amount} against limit of {limit} for grade {grade}"`
