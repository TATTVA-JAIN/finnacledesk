# Execution Plan - Module 3a: Expense Claims Tool

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Changes:**
- Import `csv` module (Python standard library) for reading the CSV file
- Import `Path` from `pathlib` to locate the CSV file
- Create a Pydantic model `GetMyExpenseClaimsInput` with no fields (empty model for input validation)
- Add the `get_my_expense_claims` function decorated with `@mcp.tool()`
- Inside the function:
  - Read asker_id using `getattr(ctx.request_context.meta, "asker_id", None)`
  - Raise ValueError if asker_id is None
  - Open and read `data/expense_claims.csv` using the csv module
  - Filter rows where employee_id matches asker_id
  - Sort by submitted_on descending (newest first)
  - Convert to list of dictionaries with all 9 fields
  - Return as JSON string with `json.dumps(..., ensure_ascii=False)`

**Why this file:** This is the MCP server where all tools are declared. The module prompt specifies this is the only file to change.

## Tests to Write

No new test files. The locked test file `tests/test_module3a.py` already has all required tests:
- `test_the_tool_exists` - checks the tool is registered
- `test_an_employee_sees_only_their_own_claims` - E017 sees only EXP-0033
- `test_claims_come_newest_first` - E012's claims are sorted correctly
- `test_each_claim_has_the_described_fields` - verifies all required fields
- `test_the_tool_takes_no_inputs` - confirms empty input schema
- `test_a_call_with_no_asker_is_refused` - error handling
- `test_an_unknown_employee_gets_no_claims` - E999 gets empty list

## Verification Commands

After implementation, run these in order:
1. `uv run pytest tests/test_module3a.py` - all 7 tests must pass
2. `uv run tools_check.py --as E017` - should list only EXP-0033
3. `uv run tools_check.py --as E012` - should list EXP-0031 and EXP-0027 (in that order)
4. `uv run check.py` - all checks must pass

## What We Will NOT Do

- Change `mcp_runtime.py` (given file, already works)
- Change `tests/test_module3a.py` (locked test file)
- Change `data/expense_claims.csv` or `data/employees.csv` (given data)
- Modify `pyproject.toml` dependencies
- Test through the chat page (the agent to call this tool comes in module 3b)
- Add caching or performance optimization (6 claims total, no need)
- Add filtering by status, date, or amount (out of scope)
- Validate CSV data integrity (assume clean data)

## Order of Work

1. Add imports (csv, Path)
2. Create the empty input Pydantic model
3. Write the tool function with:
   - Security check (asker_id or raise)
   - CSV reading
   - Filtering
   - Sorting
   - JSON serialization
4. Run tests
5. Run tools_check.py with two different employees
6. Run check.py
