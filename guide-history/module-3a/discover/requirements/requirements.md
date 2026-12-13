# Requirements - Module 3a: Expense Claims Tool

## Goal
Add a secure tool `get_my_expense_claims` to the MCP server that returns an employee's own expense claims, newest first. The tool enforces data privacy: an employee sees only their own claims, never another person's data.

## Functional Requirements

### FR1: Tool Declaration
The tool `get_my_expense_claims` is declared with `@mcp.tool()` in `finnacle_mcp_server/server.py`, following the pattern of `search_handbook`.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_exists` passes.

### FR2: Zero-Input Security Model
The tool accepts no input parameters. A Pydantic model with no fields validates the empty input. This prevents the AI model from specifying which employee's claims to fetch.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` passes.

### FR3: Read Asker from Request Metadata
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary.

**Test:** Verified by all tests - the tool uses the asker_id passed by `mcp_runtime.py`.

### FR4: Return Only the Asker's Claims
The tool reads `data/expense_claims.csv` and returns only rows where `employee_id` matches the asker_id. Unknown employees get an empty list.

**Test:** 
- `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` - E017 sees only EXP-0033
- `uv run pytest tests/test_module3a.py::test_an_unknown_employee_gets_no_claims` - E999 gets []

### FR5: Sort Newest First
Claims are sorted by `submitted_on` date in descending order (most recent first).

**Test:** `uv run pytest tests/test_module3a.py::test_claims_come_newest_first` - E012's claims are ordered EXP-0031 then EXP-0027.

### FR6: Return All Fields in Correct Format
Each claim includes all 9 fields from the CSV: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. Date fields (expense_date, submitted_on) are formatted as YYYY-MM-DD. Amount is in rupees (as an integer or float).

**Test:** `uv run pytest tests/test_module3a.py::test_each_claim_has_the_described_fields` - checks 8 required fields exist and expense_date format.

### FR7: AI Model Description
The tool's docstring describes for the AI model: what the tool returns (a JSON list of the asker's expense claims), each field and its format, that amounts are in rupees, that dates are YYYY-MM-DD, and that it takes no input.

**Test:** Manual review of the docstring and `uv run tools_check.py` output.

### FR8: JSON Output
The tool returns a JSON string (like `search_handbook` does) using `json.dumps()` with `ensure_ascii=False` for proper Unicode handling.

**Test:** `uv run tools_check.py --as E017` and `--as E012` produce valid JSON.

## Guardrails

### G1: No Asker Means Error
If `asker_id` is None (no asker in the request metadata), the tool raises a ValueError with the message "No asker_id in request metadata". This prevents unauthorized access.

**How enforced:** Check `asker_id` at the start of the tool function and raise ValueError if None.

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` - error contains "asker".

### G2: No Cross-Employee Data Leakage
The tool filters claims by exact match on `employee_id == asker_id`. No wildcard matching, no substring search, no SQL injection risk (we read CSV directly).

**How enforced:** Use Python's `==` operator on strings after reading CSV with the `csv` module.

**Test:** `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` - E017 sees only their claim.

### G3: Log to stderr Only
All logging uses `logger.info()` or `logger.error()` to write to standard error. No `print()` statements. The MCP protocol uses stdout for communication, so printing breaks the connection.

**How enforced:** Use the existing `logger` instance; no print() calls.

**Test:** `uv run tools_check.py` completes without connection errors.

### G4: Use Pinned Dependencies
The implementation uses `mcp==1.30.0` as pinned in pyproject.toml. No version changes.

**How enforced:** No changes to pyproject.toml.

**Test:** Check pyproject.toml remains unchanged.

## Out of Scope
- Modifying `mcp_runtime.py`, `tests/test_module3a.py`, or the CSV data files (given files)
- Building the agent that decides when to call this tool (that's module 3b)
- Testing through the chat page (the agent doesn't exist yet)
- Filtering by status, date range, or amount
- Pagination or limits on result count
