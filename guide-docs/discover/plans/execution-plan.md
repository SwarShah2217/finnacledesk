# Module 5: Execution plan

## Files to change

**`links.py`** (the only file that changes)

Fill in the four empty functions:

1. **`sign(payload, key)`** - Use Python's `hmac` and `hashlib` modules to compute HMAC-SHA256. Convert the payload (a string) to bytes with UTF-8 encoding, compute the HMAC with the key, and return the hexadecimal digest (64 lowercase characters).

2. **`make_token(claim_id, decision, expires_at, key)`** - Join the first three parameters with dots to form the payload, call `sign()` to get the signature, and return the four parts joined by dots.

3. **`check_token(token, key, now)`** - Split the token on dots and validate that it has exactly four parts. Use a regex to check the claim_id pattern (`EXP-` followed by digits), the decision (`approve` or `reject`), the expiry (1 to 12 digits), and the signature (64 hex characters). Reconstruct the payload from the first three parts, compute the expected signature with `sign()`, and compare it to the token's signature using `hmac.compare_digest()`. If the token is valid but the expiry is at or before `now`, return `("expired", claim_id, decision)`. Return `("invalid", "", "")` for any form or signature error, or `("ok", claim_id, decision)` if everything is correct.

4. **`record_decision(conn, claim_id, new_status)`** - Execute one UPDATE statement: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'`. Use `conn.execute()` and check the cursor's `rowcount`. Return `True` if `rowcount >= 1`, otherwise `False`. Do not commit.

## Tests to run

The module's tests are already written in `tests/test_module5.py` (locked, don't change). After implementing the four functions:

1. Run `uv run pytest tests/test_module5.py` to verify that all Module 5 tests pass.
2. Run `uv run pytest` to verify that all earlier modules' tests still pass.
3. Run `uv run approvals.py list` to see a waiting claim with its Approve and Reject links.
4. Run `uv run approvals.py decide "<approve link>"` to verify the decision is recorded, then run it again to verify it prints "Decision already recorded".
5. Run `uv run check.py` to verify code quality.

## What will not be done

- No changes to `approvals.py`, `approval_pages.py`, `tests/test_module5.py`, or any other existing files.
- No new web pages or routes.
- No changes to the database schema.
- No changes to how the key is stored or loaded.

This module is focused on cryptographic security (HMAC signatures) and concurrency safety (atomic first-click-wins). The existing infrastructure in `approvals.py` and `approval_pages.py` already handles key management, link generation, and the manager's web pages.
