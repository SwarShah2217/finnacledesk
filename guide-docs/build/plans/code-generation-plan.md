# Module 5: Code generation plan

## Steps

- [x] **Step 1:** Import the required modules at the top of `links.py`: `import hmac`, `import hashlib`, and `import re` (for the claim_id pattern validation).

- [x] **Step 2:** Implement `sign(payload, key)` to compute HMAC-SHA256. Encode the payload string as UTF-8 bytes, create an HMAC object with `hmac.new(key, payload_bytes, hashlib.sha256)`, and return `hmac_object.hexdigest()` (which produces 64 lowercase hex characters).

- [x] **Step 3:** Implement `make_token(claim_id, decision, expires_at, key)`. Build the payload by joining the first three parameters as strings with dots: `f"{claim_id}.{decision}.{expires_at}"`. Call `sign(payload, key)` to get the signature. Return the payload and signature joined with a dot: `f"{payload}.{signature}"`.

- [x] **Step 4:** Implement `check_token(token, key, now)` structure: split the token on dots, check that it has exactly 4 parts, extract claim_id, decision, expiry_str, and signature.

- [x] **Step 5:** Validate the token's form in `check_token()`: use a regex to check that claim_id matches `^EXP-\d+$`, decision is `approve` or `reject`, expiry_str matches `^\d{1,12}$`, and signature matches `^[0-9a-f]{64}$`. If any check fails, return `("invalid", "", "")`.

- [x] **Step 6:** Verify the signature in `check_token()`: reconstruct the payload from the first three parts (`f"{claim_id}.{decision}.{expiry_str}"`), compute the expected signature with `sign(payload, key)`, and compare it to the token's signature using `hmac.compare_digest(expected_signature, signature)`. If they don't match, return `("invalid", "", "")`.

- [x] **Step 7:** Check expiry in `check_token()`: convert `expiry_str` to an integer and compare it to `now`. If `now >= expiry`, return `("expired", claim_id, decision)`. Otherwise return `("ok", claim_id, decision)`.

- [x] **Step 8:** Implement `record_decision(conn, claim_id, new_status)`. Execute the UPDATE statement: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'` with parameters `(new_status, "manager", claim_id)`. Get the cursor from `conn.execute()` and check its `rowcount` attribute. Return `True` if `rowcount >= 1`, otherwise return `False`. Do not call `conn.commit()`.

- [x] **Step 9:** Run `uv run pytest tests/test_module5.py` to verify all Module 5 tests pass.

- [x] **Step 10:** Run `uv run pytest` to verify all tests (including earlier modules) pass.

- [x] **Step 11:** Run `uv run approvals.py list` to verify it shows a waiting claim with Approve and Reject links. If no claim is waiting, file RC-10 as E013 first.

- [x] **Step 12:** Run `uv run approvals.py decide "<approve link>"` to verify the decision is recorded, then run the same command again to verify it prints "Decision already recorded".

- [x] **Step 13:** Run `uv run check.py` to verify code quality passes.
