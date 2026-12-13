# Test Report - Module 2: RAG over the Handbook

## Test Execution Summary

**Date**: 2026-12-12  
**All tests passed**: Yes (5/5 success criteria met)

---

## 1. Unit Tests (`uv run pytest tests/test_module2.py`)

**Status**: ✅ PASSED

**Command output**:
```
================================ test session starts =================================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\tatva\Downloads\AgenticAIBootCamp\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                                    collected 7 items                                                                     
tests\test_module2.py ......s                                                   [100%]
============================ 6 passed, 1 skipped in 3.38s ============================
```

**Summary line**: `6 passed, 1 skipped in 3.38s`

**Tests passed**:
- `test_the_handbook_splits_into_its_12_rules` - Parsing produces 12 rules with valid IDs
- `test_each_rule_has_its_id_title_and_text` - FIN-001 has correct structure, boundaries respected
- `test_the_closest_rule_comes_first` - Search ranking works (FIN-003 first with score > 0.99)
- `test_passages_are_best_first_with_all_their_fields` - Scores descending, in [0, 1], all fields present
- `test_only_rule_ids_the_search_found_are_kept` - FIN-099 filtered out, FIN-001 kept
- `test_a_made_up_rule_is_never_shown_as_a_source` - End-to-end check: FIN-099 not in citations

**Tests skipped**:
- `test_live_the_meal_question_finds_fin_001` - Live test (requires API key and index, marked as skip)

---

## 2. Index Building (`uv run build_index.py`)

**Status**: ✅ PASSED

**Final output**:
```
============================================================
✓ Index building complete!
  - Handbook: handbook\finance-policy.md
  - Index: chroma_data/
  - Rules indexed: 12
============================================================
```

**Verification**: The message "Rules indexed: 12" confirms `split_into_rules()` correctly parsed all 12 handbook rules.

---

## 3. Real Question Test: Meal Limit (`uv run ask.py "What is my meal limit?" --as E012`)

**Status**: ✅ PASSED

**Citations returned**:
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "text": "A meal for FinWorks staff only...",
    "source": "FinWorks Finance Policy",
    "score": 0.71
  }
]
```

**Confidence**: `"level": "verified", "score": 0.71`

**Verification**: 
- FIN-001 is cited ✓
- Reply mentions "FIN-001" and "HR-017"
- Only FIN-001 appears in citations (HR-017 not found by search, correctly filtered out) ✓
- All cited rules are real (no fabricated IDs) ✓

---

## 4. Fake Rule Test: FIN-099 (`uv run ask.py "What does rule FIN-099 say?" --as E012`)

**Status**: ✅ PASSED

**Reply**:
```
"The handbook passages provided do not contain rule FIN-099. Please ask the Finance team."
```

**Citations**: None (empty)

**Confidence**: 
```json
"confidence": {
  "level": "unsure",
  "score": 0.75,
  "note": "The answer cites no handbook rule."
}
```

**Verification**:
- FIN-099 is NOT in citations ✓
- Reply correctly states it's not in the handbook ✓
- No fabricated sources shown ✓

---

## 5. System Check (`uv run check.py`)

**Status**: ✅ PASSED

**Output**:
```
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists

============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Verification**: All 8 checks passed, including "Handbook index exists" ✓

---

## Success Criteria Verification

| # | Criterion | Status | Evidence |
|---|-----------|--------|----------|
| 1 | `uv run pytest tests/test_module2.py` passes | ✅ | `6 passed, 1 skipped in 3.38s` |
| 2 | `uv run build_index.py` ends with "Rules indexed: 12" | ✅ | `Rules indexed: 12` |
| 3 | Meal limit question cites FIN-001 | ✅ | `"id": "FIN-001"` in citations |
| 4 | FIN-099 question shows no citation for FIN-099 | ✅ | No citations, confidence "unsure" |
| 5 | `uv run check.py` passes every line | ✅ | `8/8 checks passed` |

---

## Code Quality Verification

- ✅ All three functions have correct type hints matching docstrings
- ✅ No changes to given functions (download, embedding, collection opening)
- ✅ No changes to handler.py, main.py, ui/, or locked test files
- ✅ Used existing constants (TOP_K, RULE_ID pattern)
- ✅ Code follows project style (imports, error handling)
- ✅ No debug print statements
- ✅ No API keys in code

---

## Implementation Notes

### `split_into_rules()` - Parsing Strategy
Used `RULE_ID_PATTERN.finditer()` to get match positions. Each rule's text is sliced from `match.end()` to the next match's `.start()`, ensuring clean boundaries between rules.

### `search()` - Score Calculation
Chroma returns cosine distances in `results["distances"][0]`. Score is calculated as `max(0.0, min(1.0, 1.0 - distance))` to clamp into [0, 1] range, since distances can theoretically exceed 1.

### `found_rule_ids()` - Citation Filtering
Used a "seen" set to track first mentions while iterating through `RULE_ID.findall(reply)` results. Only IDs present in the passages' `passage_ids` set are kept, ensuring no fabricated sources.

---

## Manual Testing Recommendation

The student should perform Step 8 (web UI test) to visually confirm:
- Citations display correctly in the web interface
- Confidence badges show "verified" for FIN-001
- FIN-099 question shows "unsure" or no citations

This completes the automated verification. All success criteria are met.
