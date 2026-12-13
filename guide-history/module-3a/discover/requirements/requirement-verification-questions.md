# Requirement Verification Questions - Module 3a

## Question 1: Handling missing or malformed data
If `expense_claims.csv` has a row with a missing `submitted_on` date (the field we sort by), should the tool:
- **A) Skip that claim entirely** (recommended - clean data only)
- B) Put claims with missing submitted_on at the end
- C) Raise an error and fail the whole request
- D) Other (please describe)

**Recommended:** A
**Reason:** The tests expect clean JSON output, and a claim with no submission date is incomplete data.

[Answer]:

---

## Question 2: Date field format in output
The rules say dates must be YYYY-MM-DD. Should `submitted_on` also be formatted as YYYY-MM-DD in the output, or keep it as it appears in the CSV?
- **A) Format submitted_on as YYYY-MM-DD** (recommended - consistency)
- B) Keep submitted_on as-is from the CSV
- C) Other (please describe)

**Recommended:** A
**Reason:** The rule says "dates as YYYY-MM-DD" without distinguishing between date fields. Consistency helps the AI model.

[Answer]:

---

## Question 3: Empty result for unknown employee
When an employee like E999 (not in expense_claims.csv) asks for claims, the tool should:
- **A) Return an empty list []** (recommended - matches test expectation)
- B) Return an error message
- C) Other (please describe)

**Recommended:** A
**Reason:** Test `test_an_unknown_employee_gets_no_claims()` expects `claims_for("E999") == []`.

[Answer]:

---

## Question 4: Fields to include in each claim
Should the tool return all fields from expense_claims.csv, or only a subset?
- **A) Return all 9 fields** (recommended - complete information)
- B) Return only the 8 fields the test checks (omit decided_by)
- C) Other (please describe)

**Recommended:** A
**Reason:** The finance team may need all fields. The test checks 8 fields exist but doesn't forbid others.

[Answer]:

---

## Question 5: Error message when asker_id is missing
When a call comes with no asker in _meta, the error message should say:
- **A) "No asker_id in request metadata"** (recommended - specific and clear)
- B) "Unauthorized: asker required"
- C) "Missing asker"
- D) Other (please describe) 

**Recommended:** A and B
**Reason:** The test checks that "asker" appears in the error message (case-insensitive). Option A is clearest for debugging.

[Answer]:

---

## Assumptions

1. **CSV file location**: The expense_claims.csv file is in `data/expense_claims.csv` relative to the project root.
2. **CSV format**: The CSV has headers and uses comma delimiters (standard format).
3. **Sort order**: "Newest first" means sorting by `submitted_on` in descending order (most recent date first).
4. **No authentication beyond asker_id**: The tool trusts that the system (mcp_runtime.py) has already authenticated the employee and passes the correct ID.
5. **Thread safety**: Each MCP call runs in its own process/session, so we don't need locks for reading the CSV.
6. **CSV encoding**: The file uses UTF-8 encoding (Python's default for text files).
