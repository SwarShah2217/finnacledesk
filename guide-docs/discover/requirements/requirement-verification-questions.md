# Module 5: Requirements verification questions

Please fill in your answer on the `[Answer]:` line under each question.

## Question 1: Token validation order

When `check_token()` finds that a token has the right form and a valid signature, but the expiry time has passed, should it return "expired" or "invalid"?

**Options:**
A. Return "expired" (the token was real, but its time is up)  
B. Return "invalid" (treat any unusable token the same way)  
C. Check the signature only if the token hasn't expired (save computation)  
D. Other (please describe)

**Recommended:** A. The test expects "expired" for a correctly signed but old token, and "invalid" means the token itself is broken or forged.

[Answer]:  A. Return "expired". First validate the token's exact form and signature, then check its expiry. A correctly signed token is expired at or after its expiry time. Invalid or forged tokens return "invalid". The signature must cover the first three parts joined by dots (claim ID, decision and expiry). Compare signatures using hmac.compare_digest(), never ==, to prevent timing attacks.


---

## Question 2: Claim ID pattern strictness

The docstring says claim IDs "look like EXP-0035". Should `check_token()` enforce that pattern (the word EXP, a hyphen, then digits), or accept any claim_id as long as the other parts of the token are correct?

**Options:**
A. Enforce the EXP-0035 pattern (reject tokens with other claim IDs)  
B. Accept any non-empty claim_id (the signature already protects the token)  
C. Accept anything as the claim_id, including an empty string  
D. Other (please describe)

**Recommended:** A. The docstring says "claim IDs look like EXP-0035", and enforcing it in check_token() catches tokens built with test data or from another system.

[Answer]: the claim ID must look like EXP- and digits

---

## Question 3: Expiry timestamp range

The docstring says the expiry is "digits". Should `check_token()` accept any length of digits, or limit it to a reasonable Unix timestamp range (for example, 10 to 12 digits for timestamps from 2001 to 5138)?

**Options:**
A. Accept 1 to 12 digits (reasonable Unix timestamps, allows far-future expiry)  
B. Accept any length of digits (trust the signature to protect it)  
C. Accept exactly 10 digits (Unix timestamps from 2001 to 2286)  
D. Other (please describe)

**Recommended:** A. The test file uses `1_800_000_000` (10 digits), and 12 digits covers far-future times without allowing unreasonable values. The docstring already says the expiry is digits, so we enforce a sensible range.

[Answer]: A. Accept 1 to 12 digits. The expiry must contain only digits and should be converted to a Unix timestamp for comparison. A link is expired at or after its expiry time.

---

## Question 4: Empty decision in record_decision

If `record_decision()` is called with an empty string for `new_status`, should it proceed (the guarded UPDATE will still work) or should it validate that the status is not empty?

**Options:**
A. Proceed (the WHERE clause handles correctness, and the caller ensures valid status)  
B. Raise ValueError if new_status is empty  
C. Treat it as a no-op and return False  
D. Other (please describe)

**Recommended:** A. The function's contract is about atomicity (first click wins), not validation. `approvals.py` already maps "approve" to "approved" and "reject" to "rejected", so an empty status would be a programming error caught in testing, not a runtime case.

[Answer]: A. Proceed without additional validation. The function should perform one atomic UPDATE with WHERE claim_id = ? AND status = 'manager_review'. Use the UPDATE's row count to determine whether the decision was recorded. Do not read the status before updating, because simultaneous clicks could otherwise both pass the check. approvals.py handles the transaction and commits; record_decision() must not commit.

---

## Question 5: What record_decision updates

The docstring says to set `status` to `new_status` and `decided_by` to `'manager'`. Should the function also update any other columns, such as a timestamp?

**Options:**
A. Update only status and decided_by (the docstring is the contract)  
B. Also set a decided_at timestamp column  
C. Other (please describe)

**Recommended:** A. The docstring specifies exactly what to set. `approvals.py` has its own `approval_requests` table where it records the decision time separately; the claims table holds only status and decided_by.

[Answer]:  A. Update only status to new_status and decided_by to 'manager'. Do not modify any other columns or add a timestamp.

---

## Question 6: Row count interpretation in record_decision

If the UPDATE's row count is something other than 0 or 1 (for example, if the claim_id matched multiple rows due to a database error), should `record_decision()` treat that as success (first click) or raise an error?

**Options:**
A. Return True for any row count >= 1 (the claim was updated)  
B. Raise an error if the row count is not exactly 0 or 1  
C. Return False for any row count other than 1  
D. Other (please describe)

**Recommended:** A. The claim_id is the primary key, so the row count will be 0 or 1. If it's somehow greater, that means the claim was updated, which is what "first click" means. Raising an error would complicate the caller's transaction handling.

[Answer]: A. Return True for any row count greater than or equal to 1, and False when the row count is 0. The claim ID is the primary key, so normally the result will be either 0 or 1.


---

## Assumptions

Based on the existing code and tests, I am making these assumptions:

1. **The secret key is always 32 bytes.** The test uses `b"k" * 32`, and `approvals.py` creates a 32-byte key with `secrets.token_bytes(32)`.

2. **The token parts are separated by exactly one dot.** `make_token()` joins them with `.`, and `check_token()` splits on `.`.

3. **The signature is always lowercase hexadecimal.** HMAC-SHA256 produces 32 bytes, which is 64 hex characters. Python's `.hexdigest()` returns lowercase by default.

4. **`check_token()` does not access the database.** It checks only the token's form, signature and expiry. `approvals.py` handles the extra check that the expiry matches what's stored.

5. **The claims table has columns `claim_id` (primary key), `status` and `decided_by`.** This is implied by the UPDATE in `record_decision()`'s docstring.

6. **`record_decision()` is always called inside a transaction.** The docstring says it doesn't commit, and `approvals.py` shows it wrapping the call in `BEGIN IMMEDIATE` ... `COMMIT`.

If any of these assumptions are wrong, please let me know.
