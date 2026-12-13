# Requirements - Module 2: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk searches for relevant handbook rules, provides them as context to Gemini, and shows only verified sources—rule IDs the search actually found, never made-up IDs.

## Functional Requirements

### FR1: Parse handbook into searchable rules
**What**: Split the finance handbook into 12 individual rule passages, each with its rule ID, title, and text.

**How**: The `split_into_rules()` function uses the given `RULE_ID_PATTERN` regex to find rule headings (format: `### **FIN-001 Meals**`). Each rule's text starts after its heading and runs until the next heading or end of file. Any introduction text before the first rule is ignored.

**Returns**: A list of dicts, each containing:
- `rule_id`: The rule identifier (e.g., "FIN-001")
- `title`: The rule title (e.g., "Meals")  
- `text`: The rule's content (trimmed of leading/trailing whitespace)
- `full_content`: Formatted as `"{rule_id} {title}\n\n{text}"` for embedding

**Test**: `test_the_handbook_splits_into_its_12_rules()` checks we get exactly 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 contains "2,500" and doesn't include FIN-003's content.

### FR2: Search for relevant passages by meaning
**What**: Given a question, find the TOP_K (5) most relevant handbook rules using vector similarity.

**How**: The `search()` function embeds the question using `embed_question()`, queries the Chroma collection via `open_collection()`, and converts each result into a passage dict with the rule's metadata and a similarity score.

**Returns**: A list of up to 5 passage dicts, best match first, each containing:
- `rule_id`, `title`, `text`, `source`: From the passage metadata
- `score`: Similarity from 0 to 1, calculated as `max(0, min(1, 1 - distance))` where distance is Chroma's cosine distance

**Test**: `test_the_closest_rule_comes_first()` verifies the fake embedder points to FIN-003, which appears first with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` checks scores are descending, in [0, 1], and all required fields exist.

### FR3: Show only verified rule citations
**What**: Extract rule IDs from Gemini's reply, keeping only those that the search actually found, in the order the reply first mentions them.

**How**: The `found_rule_ids()` function uses the given `RULE_ID` regex pattern to find all rule IDs in the reply text, filters to keep only IDs present in the passages list, and preserves their first-mention order while removing duplicates.

**Returns**: A list of rule ID strings (e.g., `["FIN-001", "FIN-003"]`)

**Test**: `test_only_rule_ids_the_search_found_are_kept()` checks that FIN-099 (made-up) is filtered out while FIN-001 (found) is kept. `test_a_made_up_rule_is_never_shown_as_a_source()` does an end-to-end test via the handler, confirming FIN-099 doesn't appear in citations even though Gemini mentioned it.

## Guardrails

### GR1: Never show fabricated sources
**Risk**: If Gemini invents a rule ID (like FIN-099) that doesn't exist, showing it as a source would mislead users and damage trust.

**Mitigation**: The `found_rule_ids()` function filters the reply's rule IDs against the passages the search returned. Only IDs that appear in both lists are shown as citations. This is enforced in pure Python with no AI involvement, so it's deterministic and reliable.

**Test**: `test_a_made_up_rule_is_never_shown_as_a_source()` explicitly checks this scenario.

### GR2: Preserve rule boundaries in parsing
**Risk**: If a rule's text includes the next rule's content, the embeddings become confused and search quality degrades.

**Mitigation**: Each rule's text extraction stops at the next rule heading. The regex pattern `### \*\*([A-Z]+-\d{3})` marks each boundary clearly.

**Test**: `test_each_rule_has_its_id_title_and_text()` verifies FIN-001's text doesn't contain "FIN-003", proving boundaries are respected.

### GR3: Keep scores in valid range
**Risk**: Cosine distances from Chroma can theoretically produce scores outside [0, 1] if not clamped, breaking assumptions in the UI or downstream logic.

**Mitigation**: The score formula `max(0, min(1, 1 - distance))` guarantees every score is between 0 and 1, inclusive.

**Test**: `test_passages_are_best_first_with_all_their_fields()` checks `all(0.0 <= s <= 1.0 for s in scores)`.

## How Requirements Will Be Tested

1. **Unit tests** (`tests/test_module2.py`): 
   - Parsing: Check 12 rules with correct structure and boundaries
   - Search: Verify fake embedder produces expected rankings and scores
   - Filtering: Confirm made-up IDs are removed

2. **Integration test** (live test, manual):
   - Build index: `uv run build_index.py` → "Rules indexed: 12"
   - Ask question: `uv run ask.py "What is my meal limit?" --as E012` → cites FIN-001
   - Reject fake ID: `uv run ask.py "What does rule FIN-099 say?" --as E012` → no FIN-099 citation

3. **System check** (`uv run check.py`): Verifies handbook index exists and all endpoints work

4. **Manual validation**: The student checks in the web UI that sources shown match what the search found (Module 2 checklist).

## Out of Scope

- Improving search quality (e.g., reranking, hybrid search): Use Chroma's cosine similarity as-is
- Handling multi-language or OCR content: Handbook is clean English markdown
- Caching or performance optimization: Index is small (12 rules), no caching needed
- Conversational context: Module 3 will add history; this module handles single questions

