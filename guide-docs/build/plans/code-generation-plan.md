# Code Generation Plan - Module 3a

## Steps

- [x] **Step 1:** Add import statements to `finnacle_mcp_server/server.py`
  - Import `csv` from Python standard library
  - Import `Path` from `pathlib`

- [x] **Step 2:** Create the empty input Pydantic model `GetMyExpenseClaimsInput`
  - Inherits from `BaseModel`
  - Contains no fields (enforces zero-input security)
  - Add docstring: "Input validation for get_my_expense_claims. No fields: the model cannot specify an employee."

- [x] **Step 3:** Write the tool function `get_my_expense_claims`
  - Decorate with `@mcp.tool()`
  - Accept `ctx: Context` parameter only
  - Write comprehensive docstring for the AI model describing:
    - What it returns (JSON list of the asker's expense claims)
    - That it takes no input
    - Each field: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (rupees), status, decided_by, submitted_on (YYYY-MM-DD)

- [x] **Step 4:** Implement security check at start of function
  - Call `asker_id = asker_id_from(ctx)` to get who is asking
  - If `asker_id is None`, raise `ValueError("No asker_id in request metadata")`
  - Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`

- [x] **Step 5:** Read and filter the CSV file
  - Build path: `claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
  - Open with UTF-8 encoding and use `csv.DictReader`
  - Read all rows into a list
  - Filter: keep only rows where `row["employee_id"] == asker_id`

- [x] **Step 6:** Sort claims newest first
  - Sort by `submitted_on` field in descending order using `sorted()` with `reverse=True`
  - Convert submitted_on strings to dates for sorting if needed, or rely on YYYY-MM-DD string comparison (which works correctly)

- [x] **Step 7:** Return JSON output
  - Use `json.dumps(claims, ensure_ascii=False)` to serialize the filtered and sorted list
  - Return the JSON string

- [x] **Step 8:** Run all tests
  - Execute `uv run pytest tests/test_module3a.py`
  - Verify all 7 tests pass

- [x] **Step 9:** Run manual verification commands
  - Execute `uv run tools_check.py --as E017` - expect only EXP-0033
  - Execute `uv run tools_check.py --as E012` - expect EXP-0031, EXP-0027 in that order

- [x] **Step 10:** Run full system check
  - Execute `uv run check.py`
  - Verify all checks pass

## Implementation Notes

**Why no type conversion for dates:** The CSV already has dates in YYYY-MM-DD format, and sorting these strings lexicographically gives correct chronological order because of the ISO 8601 format.

**Why Path(__file__).parent.parent:** The tool file is in `finnacle_mcp_server/server.py`, so `.parent` gives `finnacle_mcp_server/`, and `.parent.parent` gives the project root where `data/` lives.

**Why log before reading CSV:** If CSV reading fails, we still see who tried to call the tool. Useful for debugging.

**Why use csv.DictReader:** Returns each row as a dictionary with field names as keys, which we can directly filter, sort, and serialize to JSON.
