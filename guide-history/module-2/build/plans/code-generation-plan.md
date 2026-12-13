# Code Generation Plan - Module 2: RAG over the Handbook

## Implementation Steps

### Step 1: Implement `split_into_rules()` in build_index.py
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] For each match, extract rule_id (group 1) and title (group 2)
- [x] Calculate text boundaries: start = end of current match, end = start of next match (or end of text)
- [x] Extract and strip the text between boundaries
- [x] Build full_content string as `f"{rule_id} {title}\n\n{text}"`
- [x] Append dict with rule_id, title, text, full_content to results list
- [x] Return the list of rule dicts

**Testing checkpoint**: Run `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` and `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text`

**Explanation**: The regex `finditer()` gives us match objects with the position and groups. We use the position (match.end()) of one heading as the start of that rule's text, and the position (match.start()) of the next heading as the end. For the last rule, we use the end of the entire text. This ensures each rule's text stops exactly at the next heading, preventing rules from swallowing each other.

---

### Step 2: Implement `search()` in handbook_search.py
- [x] Call `embed_question(question)` to get the query vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query collection with `collection.query(query_embeddings=[query_vector], n_results=TOP_K)`
- [x] Extract results from query response (ids, distances, metadatas)
- [x] Handle empty results case by returning empty list
- [x] For each result, build passage dict:
  - [x] Extract rule_id, title, text, source from metadata
  - [x] Calculate score as `max(0.0, min(1.0, 1.0 - distance))`
  - [x] Add all fields to passage dict
- [x] Return list of passage dicts

**Testing checkpoint**: Run `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first` and `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields`

**Explanation**: Chroma's `query()` method returns a dict with lists: `ids[0]` has the rule IDs, `distances[0]` has the cosine distances, and `metadatas[0]` has the metadata dicts we stored. The `[0]` index is because Chroma supports batch queries, but we're only sending one question. The score calculation uses `max(0, min(1, 1 - distance))` to clamp the result into [0, 1] - cosine distance is typically 0 to 2, so `1 - distance` could go negative, which we prevent.

---

### Step 3: Implement `found_rule_ids()` in handbook_search.py
- [x] Extract rule IDs from passages into a set for fast lookup: `passage_ids = {p["rule_id"] for p in passages}`
- [x] Find all rule ID matches in reply using `RULE_ID.findall(reply)`
- [x] Filter matches to keep only IDs that exist in passage_ids
- [x] Remove duplicates while preserving first-mention order using a seen set
- [x] Return filtered list of rule IDs

**Testing checkpoint**: Run `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` and `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source`

**Explanation**: The regex `findall()` returns all matches in the reply as a list of strings. We iterate through this list in order (preserving the reply's mention order). For each ID, we check if it's in the `passage_ids` set (fast O(1) lookup) and if we haven't seen it yet (to handle duplicates). This ensures only the first mention of each real rule ID is kept.

---

### Step 4: Run all unit tests
- [x] Execute `uv run pytest tests/test_module2.py -v` (verbose mode)
- [x] Verify all tests pass except the live test (which is marked skip)
- [x] Check output shows 6 passed, 1 skipped

**Expected output pattern**:
```
test_the_handbook_splits_into_its_12_rules PASSED
test_each_rule_has_its_id_title_and_text PASSED
test_the_closest_rule_comes_first PASSED
test_passages_are_best_first_with_all_their_fields PASSED
test_only_rule_ids_the_search_found_are_kept PASSED
test_a_made_up_rule_is_never_shown_as_a_source PASSED
test_live_the_meal_question_finds_fin_001 SKIPPED
```

---

### Step 5: Build the handbook index
- [x] Run `uv run build_index.py`
- [x] Verify it completes without errors
- [x] Check final output line shows "Rules indexed: 12"
- [x] Verify `chroma_data/` directory is created with index files

**Explanation**: This step uses our `split_into_rules()` function to parse the handbook, then embeds each rule and stores it in Chroma. The "Rules indexed: 12" message comes from the existing `main()` function, confirming our parsing found all 12 rules.

---

### Step 6: Test with real questions via CLI
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify response includes FIN-001 in citations
- [x] Check that all cited rules exist (no fabricated IDs)
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 does NOT appear in citations (even if mentioned in reply text)

**Explanation**: The first question should trigger a search that finds FIN-001 (the Meals rule), and Gemini should cite it in the reply. The second question asks about a non-existent rule, so even if Gemini mentions FIN-099 in its reply, our `found_rule_ids()` function should filter it out from the citations.

---

### Step 7: Run system check
- [x] Execute `uv run check.py`
- [x] Verify all 8 checks pass, including "Handbook Index (Module 2)"
- [x] Check output shows "8/8 checks passed"

---

### Step 8: Manual test via web interface
- [ ] Start the server with `uv run main.py` (if not already running)
- [ ] Open browser to `http://127.0.0.1:8000`
- [ ] Send message "What is my meal limit?" as employee E012
- [ ] Verify citations section shows FIN-001 with correct title and text
- [ ] Verify confidence level is "verified" or "partial"
- [ ] Send message "What does rule FIN-099 say?"
- [ ] Verify no citation is shown for FIN-099 (confidence "unsure" or no citations)

---

## Code Quality Checklist

Before marking complete:
- [x] All three functions have correct type hints matching their docstrings
- [x] No changes to given functions (download, embed_passages, embed_question, open_collection)
- [x] No changes to handler.py, main.py, ui/, or test files
- [x] No hardcoded values that duplicate existing constants (use TOP_K, RULE_ID pattern, etc.)
- [x] Code follows existing style in the files (imports, logging, error handling)
- [x] No debug print statements left in code
- [x] No API keys or secrets in code (they stay in .env)

## Success Criteria Verification

All five success criteria from the module prompt must pass:

1. ✓ `uv run pytest tests/test_module2.py` passes (live test skipped) - **PASSED: 6 passed, 1 skipped**
2. ✓ `uv run build_index.py` ends with "Rules indexed: 12" - **PASSED: "Rules indexed: 12"**
3. ✓ `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 - **PASSED: Citations include FIN-001**
4. ✓ `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099 - **PASSED: No citations, confidence "unsure"**
5. ✓ `uv run check.py` passes every line - **PASSED: 8/8 checks passed**

