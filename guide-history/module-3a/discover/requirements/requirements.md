# Requirements: Module 3a - Expense Claims Tool

## Goal

Add a tool `get_my_expense_claims` to the MCP server that returns an employee's own expense claims as JSON, sorted by expense date (newest first). The tool enforces data privacy: an employee sees only their own claims, never another employee's data.

## Functional Requirements

### FR1: Return the asker's expense claims only
The tool reads `data/expense_claims.csv` and returns only the rows where `employee_id` matches the asker. Each claim is a JSON object with all CSV fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`.

**Test:** `test_an_employee_sees_only_their_own_claims` calls the tool as E017 and verifies the result contains only claim EXP-0033.

### FR2: Sort by expense date, newest first
The tool returns claims sorted by `expense_date` in descending order, so the most recent expense appears first in the list.

**Test:** `test_claims_come_newest_first` calls the tool as E012 and verifies the claims are ordered [EXP-0031, EXP-0027] (expense dates 2026-12-02 and 2026-11-20).

### FR3: Return all CSV fields in each claim
Each claim object includes every field from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`. Dates remain in YYYY-MM-DD format; amounts are integers (rupees).

**Test:** `test_each_claim_has_the_described_fields` checks that the claim object has all 8 expected fields and that `expense_date` is formatted as YYYY-MM-DD.

### FR4: Accept no inputs
The tool has zero parameters, enforced by a Pydantic model with no fields. The AI model cannot pass an employee ID or any other argument.

**Test:** `test_the_tool_takes_no_inputs` reads the tool's input schema and verifies it has no properties.

### FR5: Read the asker from request metadata
The tool reads who is asking with `getattr(ctx.request_context.meta, "asker_id", None)`. The desk sets this in `_meta`; the model never sees or controls it.

**Test:** All test functions use `call_tool(session, TOOL, {}, asker_id)` which puts the asker in `_meta`, not in the tool's arguments.

### FR6: Fail when no asker is provided
If `asker_id` is `None` or missing from the request metadata, the tool raises an error with a message that includes the word "asker".

**Test:** `test_a_call_with_no_asker_is_refused` calls the tool without passing `meta`, verifies `result.isError` is true, and checks the error message mentions "asker".

### FR7: Return empty list for unknown employees
If the asker's employee ID doesn't appear in the CSV, the tool returns an empty JSON list `[]` rather than raising an error.

**Test:** `test_an_unknown_employee_gets_no_claims` calls the tool as E999 and verifies the result is an empty list.

## Guardrails

### G1: The model cannot name an employee
The tool accepts zero inputs. This is enforced at the Pydantic schema level, so the MCP framework rejects any attempt to pass arguments, before the tool function runs.

**How enforced:** A Pydantic `BaseModel` with no fields defines the input schema. The test `test_the_tool_takes_no_inputs` verifies this by checking `inputSchema["properties"]` is empty.

### G2: The asker comes from the system, not the model
The tool reads `asker_id` from `ctx.request_context.meta`, which the desk's `mcp_runtime.py` sets. The model writes tool arguments only, never metadata.

**How enforced:** The tool function's signature includes `ctx: Context` but no other parameters. The `asker_id_from(ctx)` helper extracts the value from metadata using `getattr()`.

### G3: No sensitive data leaks through stdout
The MCP server communicates over standard output. Any print statement or unhandled exception that writes to stdout breaks the connection. All logging goes to standard error.

**How enforced:** The tool uses `logger.info(...)` which writes to stderr. No `print()` calls exist in the tool code.

### G4: CSV errors fail loudly
If `data/expense_claims.csv` is missing, unreadable, or malformed, the tool raises an exception. The MCP runtime catches it and returns an error result with `isError=true`.

**How enforced:** Python's `csv.DictReader` raises exceptions on file errors; these propagate to the MCP framework, which marks the result as an error.

## Out of Scope

- Filtering claims by status, date range, or category (the tool returns all of the asker's claims)
- Pagination (the CSV is small; all claims are returned)
- Writing, updating, or deleting claims
- Validating that the asker exists in `employees.csv`
- Caching CSV data between calls
