# Code Generation Plan: Module 4

## Steps

- [x] **Step 1:** Write helper function `_normalize_vendor(vendor)` that converts to uppercase and collapses runs of whitespace to single spaces using `" ".join(vendor.upper().split())`

- [x] **Step 2:** Parse the expense_date string to a date object with `date.fromisoformat(claim["expense_date"])`

- [x] **Step 3:** Build the duplicate-check set: create a set of `(normalized_vendor, expense_date)` tuples from `earlier_claims` using a set comprehension

- [x] **Step 4:** Implement FIN-001 check - look up `claim["grade"]` in `rules["meal_limit"]`; if found, check if `claim["amount"] <= limit`; create check dict with rule_id, name, what was checked (amount vs limit), and passed boolean

- [x] **Step 5:** Implement FIN-003 check - calculate `age_days = (today - expense_date).days`; check if `age_days <= rules["max_age_days"]`; create check dict with rule_id, name, what was checked (age vs threshold), and passed boolean

- [x] **Step 6:** Implement FIN-008 check - normalize the claim's vendor and check if `(normalized_vendor, expense_date) in earlier_set`; create check dict with rule_id, name, what was checked (vendor and date), and passed boolean (True if NOT a duplicate)

- [x] **Step 7:** Build the checks list in order: `[fin_001_check, fin_003_check, fin_008_check]`

- [x] **Step 8:** Determine decision and decided_by using the priority: if FIN-008 failed return refused/FIN-008, else if FIN-003 failed return refused/FIN-003, else if FIN-001 failed return manager_review/"", else return approved/AUTO-001

- [x] **Step 9:** Return the result dict with keys: decision, decided_by, checks

- [x] **Step 10:** Run `uv run pytest tests/test_module4.py` and verify all tests pass

- [x] **Step 11:** Run `uv run pytest` to verify all earlier module tests still pass

- [x] **Step 12:** Run `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` and verify it shows "Approved automatically (AUTO-001)"

- [x] **Step 13:** Run `uv run check.py` and verify every line passes
