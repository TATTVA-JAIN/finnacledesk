# Module 4: Claim Decision in Code - Requirements

## Goal
Implement `decide_claim()` in `claim_rules.py` to enforce three financial rules in pure Python, making the final decision on whether to approve, refuse, or escalate an expense claim to a manager. This function is the safety layer that prevents AI manipulation: the AI reads the receipt, but code makes the money decision.

## Functional Requirements

### FR1: Meal limit validation (FIN-001)
Check that the claim amount is at or below the meal limit for the employee's grade.
- Grade 1: ₹1,500
- Grade 2: ₹2,000  
- Grade 3: ₹2,500
- If the grade is not in the rules (e.g., grade "4" or empty ""), the function cannot validate the limit, so it sends to manager review.
- Exactly at the limit passes (e.g., ₹2,500 for grade 3 passes, ₹2,501 fails).

**Tested by:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR2: 30-day deadline validation (FIN-003)
Check that the expense is at most 30 days old (from expense_date to today).
- 30 days old passes
- 31 days old fails and is refused
- Compare dates as `datetime.date` objects, never as strings

**Tested by:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: Duplicate detection (FIN-008)
Check that no earlier claim exists with the same vendor and expense date.
- Vendors match ignoring case and collapsing multiple spaces: "Cafe  Aroma " equals "CAFE AROMA"
- Build a set of (normalized_vendor, date) pairs once from earlier_claims for O(1) lookup
- If a duplicate is found, refuse with decided_by "FIN-008"

**Tested by:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

### FR4: Decision logic
Execute all three checks in order (FIN-001, FIN-003, FIN-008) and record each result. Then decide:
- If FIN-008 failed (duplicate): **refused** with decided_by "FIN-008"
- Else if FIN-003 failed (deadline): **refused** with decided_by "FIN-003"  
- Else if FIN-001 failed or grade unknown: **manager_review** with decided_by ""
- Else all three passed: **approved** with decided_by "AUTO-001"

Duplicates take precedence over deadline failures.

**Tested by:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`

### FR5: Check recording
Each check must record four fields:
- `rule_id`: "FIN-001", "FIN-003", or "FIN-008"
- `name`: Short description (e.g., "Meal limit", "30-day deadline", "No duplicate")
- `checked`: What was compared with enough context to understand (e.g., "2501 against limit of 2500 for grade 3")
- `passed`: Boolean

**Tested by:** `test_each_check_says_what_was_compared`

## Guardrails

### G1: Pure function - no external dependencies
`decide_claim()` must not call:
- AI models or APIs
- File system (no reading CSVs or config files)
- Database (no queries)
- System clock (today arrives as an argument)

**Why:** A pure function is easy to test, deterministic, and cannot be manipulated by external inputs. All data it needs arrives as arguments, making every decision traceable and reproducible.

**Enforced by:** Function signature requires all inputs as parameters. Tests pass everything explicitly with no mocks needed.

### G2: Conservative approval - anything unclear goes to humans
If any condition is ambiguous or unverifiable:
- Unknown grade → manager_review
- Over limit → manager_review
- Missing data → manager_review

Never approve when in doubt. Only refuse when rules explicitly say so (duplicate or late).

**Why:** Auto-approval means money leaves the company. If we can't verify safety, a person must review. Refusals are also explicit: they tell the employee exactly why.

**Enforced by:** Decision logic checks for all pass conditions before approving. Default path is manager_review.

### G3: Efficient duplicate checking
Build the duplicate set once, then perform O(1) lookups for each check.

**Why:** An employee might have hundreds of earlier claims. Building the set once makes the check fast regardless of history size.

**Enforced by:** Code structure - set is built before the FIN-008 check.

## How Requirements Are Tested

| Requirement | Test Method | Pass Criteria |
|-------------|-------------|---------------|
| FR1 Meal limit | Unit tests with varying amounts and grades | Exactly at limit passes, one rupee over goes to manager |
| FR2 Deadline | Unit tests with dates 30 and 31 days old | 30 passes, 31 refused |
| FR3 Duplicates | Unit tests with matching vendor/date pairs | Normalized vendor match detected |
| FR4 Decision logic | Unit tests for each outcome path | Correct decision and decided_by returned |
| FR5 Check recording | Test inspects checks array | All checks present with required fields |
| G1 Pure function | Tests call with no mocks or fixtures | Function works with plain arguments |
| G2 Conservative approval | Tests for edge cases | Unknown grade → manager_review |
| G3 Performance | Code review | Set built once, used for lookup |

**Integration test:** File RC-14 as E012 through the full flow, verify AUTO-001 approval.

**All tests pass:** `uv run pytest tests/test_module4.py` and `uv run pytest` (all modules), `uv run check.py`
