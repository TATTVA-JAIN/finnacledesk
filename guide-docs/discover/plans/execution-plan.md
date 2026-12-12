# Execution Plan - Module 2: RAG over the Handbook

## Overview

This module adds three functions to enable retrieval-augmented generation (RAG). The functions parse the handbook, search it by meaning using vector embeddings, and filter citations to show only verified sources.

## Files to Change

### 1. `build_index.py` - Add rule parsing logic
**Function**: `split_into_rules(text: str) -> list[dict]`

**Current state**: Raises `NotImplementedError`

**Changes**:
- Use `RULE_ID_PATTERN` to find all rule headings (matches `### **FIN-001 Meals**` format)
- Extract rule_id (group 1) and title (group 2) from each match
- For each rule, extract text from end of heading to start of next heading (or end of file)
- Strip whitespace from text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with rule_id, title, text, full_content

**Why here**: This function is called by `main()` in build_index.py during index creation. It needs access to `RULE_ID_PATTERN` already defined in this file.

---

### 2. `handbook_search.py` - Add search and filtering logic
**Function 1**: `search(question: str) -> List[dict]`

**Current state**: Raises `NotImplementedError`

**Changes**:
- Call `embed_question(question)` to get the question's vector
- Call `open_collection()` to get the Chroma collection
- Query the collection with the question vector, requesting TOP_K results
- For each result, extract metadata and calculate score as `max(0, min(1, 1 - distance))`
- Build passage dict with rule_id, title, text, source (from metadata) and score
- Return list of passages in best-first order

**Why here**: This function uses the given helpers `embed_question()` and `open_collection()` already in this file. It's called by `handler.py` and will also be used by the MCP server in Module 3.

---

**Function 2**: `found_rule_ids(reply: str, passages: List[dict]) -> List[str]`

**Current state**: Raises `NotImplementedError`

**Changes**:
- Use the given `RULE_ID` regex to find all rule IDs in the reply text
- Build a set of rule IDs from the passages list for fast lookup
- Filter the reply's rule IDs to keep only those in the passages set
- Preserve first-mention order and remove duplicates
- Return filtered list of rule IDs

**Why here**: This function is pure Python logic that works with the search results. It's called by `handler.py` after Gemini returns a reply, to filter citations before showing them to the user.

## Tests to Write

No new test files needed. The locked test file `tests/test_module2.py` already contains comprehensive tests:

- `test_the_handbook_splits_into_its_12_rules()` - Parsing produces 12 rules
- `test_each_rule_has_its_id_title_and_text()` - Rule structure and boundaries
- `test_the_closest_rule_comes_first()` - Search ranking works
- `test_passages_are_best_first_with_all_their_fields()` - Score calculation and ordering
- `test_only_rule_ids_the_search_found_are_kept()` - Citation filtering
- `test_a_made_up_rule_is_never_shown_as_a_source()` - End-to-end fabrication prevention
- `test_live_the_meal_question_finds_fin_001()` - Live search (manual, requires index)

## What Will Not Change

Per the module requirements, these files remain unchanged:

- `handler.py` - Already calls `search_handbook()` and `found_rule_ids()`, no changes needed
- `main.py` - Server routes unchanged
- `ui/` - Chat interface unchanged
- `gemini_client.py` - AI client unchanged
- `tests/test_module2.py` - Locked test file
- `data/employees.csv` - Employee data unchanged
- `.env` - Keys stay in environment file
- `build_index.py` - Only `split_into_rules()` changes; download, embedding, and storage logic unchanged
- `handbook_search.py` - Only `search()` and `found_rule_ids()` change; `open_collection()` and `embed_question()` unchanged

## Work Units

This module has **one work unit**: implement the three functions. They work together as a cohesive RAG pipeline:

1. **Parse** (split_into_rules) → Creates searchable passages
2. **Search** (search) → Finds relevant passages by meaning  
3. **Filter** (found_rule_ids) → Shows only verified sources

The functions are independent enough to implement in sequence, but they're tested together in the end-to-end flow.

## Verification Steps

After implementation:

1. Run unit tests: `uv run pytest tests/test_module2.py`
2. Build the index: `uv run build_index.py` (should show "Rules indexed: 12")
3. Test meal question: `uv run ask.py "What is my meal limit?" --as E012` (should cite FIN-001)
4. Test fake rule: `uv run ask.py "What does rule FIN-099 say?" --as E012` (should not cite FIN-099)
5. Run system check: `uv run check.py` (all PASS)
6. Manual test: Use web UI to verify citations shown match search results

## Dependencies and Order

The three functions have this dependency chain:

1. **split_into_rules()** must work first - Without it, `build_index.py` can't create the index
2. **search()** needs the index - Requires `build_index.py` to have run successfully
3. **found_rule_ids()** needs search results - Works on the passages `search()` returns

Implementation order: split_into_rules → search → found_rule_ids (matches the data flow through the system).

