# Requirements Verification Questions: Module 3a

These questions clarify design choices before writing the requirements document. Each has options A to D and a last option for custom answers.

---

## Question 1: What should the tool return when an employee has no expense claims?

**A.** Return an empty JSON list `[]` (recommended)  
**B.** Return a JSON object with a message like `{"message": "No claims found"}`  
**C.** Raise an error  
**D.** Return `null`

**Recommendation:** A — An empty list is the standard pattern for "no results found" and simplest for the model to handle.

**Why:** Consistency with typical API patterns; the model can check the list length without special error handling.

**[Answer]:** A. Return an empty JSON list `[]`

---

## Question 2: How should the tool handle CSV parsing errors (corrupted file, missing columns)?

**A.** Raise an error that the MCP runtime will catch and return to the caller (recommended)  
**B.** Log the error to stderr and return an empty list  
**C.** Return a JSON error object  
**D.** Let the Python exception propagate uncaught

**Recommendation:** A — The MCP framework handles exceptions properly by marking the result as an error; this is consistent with the "no asker" case.

**Why:** The MCP protocol has built-in error handling; we should use it rather than inventing a custom error format.

**[Answer]:** A. Raise an error that the MCP runtime will catch and return to the caller 

---

## Question 3: Should the tool validate that the asker_id exists in employees.csv?

**A.** No, just filter claims by the asker_id; unknown employees get an empty list (recommended)  
**B.** Yes, raise an error if the employee doesn't exist  
**C.** Yes, log a warning to stderr but still return results  
**D.** Check only for the locked tests, not in production code

**Recommendation:** A — The test `test_an_unknown_employee_gets_no_claims` expects an empty list, not an error.

**Why:** An employee not in the CSV might be new or from a different data source; the tool should be defensive.

**[Answer]:** A. No, just filter claims by the asker_id; unknown employees get an empty list 

---

## Question 4: What fields should each claim object include in the JSON response?

**A.** All fields from the CSV: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on (recommended)  
**B.** Only the fields the test checks: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on  
**C.** A subset for privacy: claim_id, expense_date, vendor, category, amount, status  
**D.** Other (please describe)

**Recommendation:** B — The test `test_each_claim_has_the_described_fields` checks exactly 8 fields and doesn't include `decided_by`.

**Why:** We should match what the test expects; including extra fields might be okay, but omitting expected ones will fail the test.

**[Answer]:** Every column in data/expense_claims.csv.

---

## Question 5: Should "newest first" be sorted by expense_date or submitted_on?

**A.** Sort by submitted_on descending (newest submission first) (recommended)  
**B.** Sort by expense_date descending (most recent expense first)  
**C.** Sort by claim_id descending (assuming higher IDs are newer)  
**D.** Other (please describe)

**Recommendation:** A — "Newest" in the context of expense claims typically means "most recently submitted," which is `submitted_on`.

**Why:** The test `test_claims_come_newest_first` expects `["EXP-0031", "EXP-0027"]` for E012. Looking at the CSV:
- EXP-0031: expense_date=2026-12-02, submitted_on=2026-12-02
- EXP-0027: expense_date=2026-11-20, submitted_on=2026-11-21

EXP-0031 comes first, which matches sorting by submitted_on (2026-12-02 > 2026-11-21) or by expense_date (2026-12-02 > 2026-11-20). We need to confirm which field to use.

**[Answer]:** The expense date, so 'my last claim' is the first one." Kiro may recommend the date submitted and say the test requires it. The test doesn't require it. Keep the expense date.

---

## Question 6: Should amounts include the currency or be numeric only?

**A.** Numeric only, as integers (650, 900, 1840, etc.) (recommended)  
**B.** Numeric as floats (650.0, 900.0, 1840.0)  
**C.** Strings with currency symbol ("₹650", "₹900")  
**D.** Other (please describe)

**Recommendation:** A — The description says "amounts in rupees," which implies the unit is documented but not in the data itself; integer amounts are simpler.

**Why:** The CSV has integer values; keeping them as integers avoids floating-point issues and matches the source data format.

**[Answer]:** As whole numbers, as they are in the file, with no ₹ sign.

---

## Assumptions I'm making

1. **CSV file location:** The tool will read `data/expense_claims.csv` relative to the project root (where `pyproject.toml` is).

2. **CSV encoding:** The file is UTF-8 encoded (Python's csv module default).

3. **Date format in CSV:** Dates are already in YYYY-MM-DD format and don't need conversion.

4. **Thread safety:** Each tool call opens and reads the CSV file fresh, so no caching or shared state is needed.

5. **Performance:** The CSV is small enough (6 rows in the sample) that reading it on every call is acceptable.

6. **Field names:** The CSV header matches exactly: `claim_id,employee_id,expense_date,vendor,category,amount,status,decided_by,submitted_on`

Please fill in your answers after each `[Answer]:` line, then let me know when you're ready for me to write the requirements document.
