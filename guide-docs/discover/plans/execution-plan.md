# Execution Plan: Module 3a

## Files to change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Changes:**
- Create a Pydantic input model `GetMyExpenseClaimsInput` with no fields (empty class body)
- Add the `@mcp.tool()` decorated function `get_my_expense_claims` that:
  - Takes no input parameters (enforced by the empty Pydantic model)
  - Takes `ctx: Context` to access request metadata
  - Reads the asker with `asker_id_from(ctx)` (the existing helper)
  - Raises an error if no asker is provided
  - Opens and reads `data/expense_claims.csv` using Python's `csv.DictReader`
  - Filters claims where `employee_id` matches the asker
  - Sorts by `expense_date` descending (newest first)
  - Returns the claims as JSON using `json.dumps()`
- Write a docstring that describes the tool for the AI model: what it returns, the field formats (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input
- Log the asker to stderr using `logger.info()`

**Why only this file:** The MCP server is where tools are defined. The runtime (`mcp_runtime.py`) already passes the asker in metadata, and the tests are locked.

## Tests to run

1. **`uv run pytest tests/test_module3a.py`** — Runs all 7 locked tests that verify the tool's behavior
2. **`uv run tools_check.py --as E017`** — Manual check that E017 sees only their claim (EXP-0033)
3. **`uv run tools_check.py --as E012`** — Manual check that E012 sees only their claims
4. **`uv run check.py`** — Lints and style checks

## What I will not do

- Change `mcp_runtime.py` (already passes asker in metadata correctly)
- Change `tests/test_module3a.py` (locked test file)
- Change `data/expense_claims.csv` or `data/employees.csv` (given data files)
- Add caching or database integration (CSV is the data source)
- Add filtering by status or date range (returns all of the asker's claims)
- Validate that the asker exists in `employees.csv` (unknown employees get an empty list)

## Work units

This is one unit of work:
1. Add the tool to `server.py` with proper input validation, error handling, CSV reading, filtering, and sorting
2. Run all four test commands and verify they pass
