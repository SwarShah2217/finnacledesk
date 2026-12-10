# Execution Plan: Module 4

## Files to change

1. **`claim_rules.py`** - Fill in the `decide_claim()` function body with the three rules

## Implementation order

### 1. Parse and normalize inputs
- Parse the expense_date string to a `datetime.date` object using `date.fromisoformat()`
- Build a helper function `_normalize_vendor(vendor: str) -> str` that converts to uppercase and collapses whitespace to single spaces
- Build the set of normalized (vendor, date) pairs from `earlier_claims` for fast duplicate lookup

### 2. Implement the three checks
- **FIN-001 check**: Look up the grade in `rules["meal_limit"]`. If found, compare `claim["amount"] <= limit`. Record what was checked and pass/fail.
- **FIN-003 check**: Calculate age as `(today - expense_date).days`. Pass if `<= rules["max_age_days"]`, fail otherwise. Record the age and threshold.
- **FIN-008 check**: Normalize the claim's vendor and check if `(normalized_vendor, expense_date)` exists in the earlier claims set. Fail if found, pass otherwise.

### 3. Determine the decision
- If FIN-008 failed (duplicate): return `{"decision": "refused", "decided_by": "FIN-008", "checks": [...]}`
- Else if FIN-003 failed (deadline): return `{"decision": "refused", "decided_by": "FIN-003", "checks": [...]}`
- Else if FIN-001 failed (over limit or unknown grade): return `{"decision": "manager_review", "decided_by": "", "checks": [...]}`
- Else all passed: return `{"decision": "approved", "decided_by": "AUTO-001", "checks": [...]}`

## Tests to run

1. `uv run pytest tests/test_module4.py` - the locked tests for this module
2. `uv run pytest` - all tests including earlier modules
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` - end-to-end test through the chat route
4. `uv run check.py` - linting and type checks

## What we will not do

- We will not change any other files besides `claim_rules.py`
- We will not modify `tests/test_module4.py` (it's locked)
- We will not add AI calls, file access, database queries, or system clock calls to `decide_claim()`
- We will not add extra features beyond the three required rules

## Why this is safe

The function is pure and deterministic - same inputs always produce the same outputs. It has no side effects and cannot be manipulated by adversarial input because it operates only on structured data that has already been extracted and validated. The fail-safe design sends anything unclear to manager review rather than auto-approving, which protects the company's money.
