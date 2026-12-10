# Code Generation Plan: Module 3a

## Steps to implement the get_my_expense_claims tool

### Step 1: Create the empty Pydantic input model
- [x] Add `class GetMyExpenseClaimsInput(BaseModel):` after the existing `SearchHandbookInput` class
- [x] Leave the class body empty (use `pass` or just the docstring) so it accepts no fields
- [x] This enforces that the tool takes zero parameters at the schema level

**Why this order:** Define the input model before the tool function that references it, following the pattern of `SearchHandbookInput` and `search_handbook`.

### Step 2: Write the tool function signature and docstring
- [x] Add `@mcp.tool()` decorator
- [x] Define function: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Write the docstring for the AI model that describes:
  - What the tool does (retrieves the calling employee's expense claims)
  - Input: explicitly state "Takes no input"
  - Output: JSON list of claim objects, newest expense first
  - Each field and its format: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (rupees, as integer), status, decided_by, submitted_on (YYYY-MM-DD)

**Why this order:** The docstring is what the AI model sees, so it must be clear and complete before we write the implementation.

### Step 3: Extract and validate the asker
- [x] Call `asker_id = asker_id_from(ctx)` to read who is asking from metadata
- [x] Check `if not asker_id:` and raise `ValueError("No asker provided in request metadata")`
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why this order:** Validate the asker first, before any file I/O, so invalid calls fail fast.

### Step 4: Read and filter the CSV file
- [x] Import `csv` at the top of the file (add to existing imports)
- [x] Import `Path` from `pathlib` (add to existing imports)
- [x] Open `data/expense_claims.csv` using `Path(__file__).parent.parent / "data" / "expense_claims.csv"` for a path relative to the server file
- [x] Use `with open(..., encoding="utf-8", newline="") as f:` for safe file handling
- [x] Create `reader = csv.DictReader(f)`
- [x] Filter with a list comprehension: `[row for row in reader if row["employee_id"] == asker_id]`

**Why this order:** File reading comes after validation; filtering happens as we read to build the list in one pass.

### Step 5: Sort the claims by expense date descending
- [x] Sort the filtered list: `claims.sort(key=lambda c: c["expense_date"], reverse=True)`
- [x] This puts the newest expense_date first (descending order)

**Why this order:** Sort after filtering, so we only sort the claims that will be returned.

### Step 6: Convert amounts to integers and return JSON
- [x] Loop through claims and convert the `amount` field: `int(claim["amount"])`
- [x] Return `json.dumps(claims, ensure_ascii=False)` to serialize as JSON

**Why this order:** Type conversion happens just before serialization; the CSV reader returns strings, but the requirements specify integer amounts.

### Step 7: Run the locked tests
- [x] Run `uv run pytest tests/test_module3a.py` and verify all tests pass
- [x] Check the output for the summary line (e.g., "7 passed in X.XXs")

### Step 8: Run the manual verification commands
- [x] Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033
- [x] Run `uv run tools_check.py --as E012` and verify it lists EXP-0031 and EXP-0027
- [x] Run `uv run check.py` and verify every line passes

### Step 9: Write the test report
- [x] Document the real output from each command (quote the actual results)
- [x] Verify against the success criteria in the module prompt
