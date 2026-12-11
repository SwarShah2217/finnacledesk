# Module 5: Requirements

## Goal

Fill in four functions in `links.py` so the manager can decide claims that need review. Each claim gets an Approve link and a Reject link that carry an HMAC-SHA256 signature. A forged or changed link is refused, and only the first click counts: pressing Approve twice, or Approve then Reject, leaves the first decision in place.

## Functional requirements

**FR1: Sign a payload with HMAC-SHA256**  
`sign(payload, key)` returns the HMAC-SHA256 signature of the payload (a string, encoded as UTF-8) using the given key (bytes). The signature is 64 lowercase hexadecimal characters.

**FR2: Make a signed token**  
`make_token(claim_id, decision, expires_at, key)` returns a token in the form `claim_id.decision.expires_at.signature`, where the signature is `sign()` of the first three parts joined by dots.

**FR3: Validate a token**  
`check_token(token, key, now)` checks the token's form, signature and expiry. It returns a tuple `(outcome, claim_id, decision)`:
- The claim_id must match the pattern `EXP-` followed by digits (for example, `EXP-0035`).
- The decision must be exactly `approve` or `reject`.
- The expiry must be 1 to 12 digits.
- The signature must be exactly 64 lowercase hexadecimal characters, and must match `sign()` of the first three parts joined by dots. The signature is compared with `hmac.compare_digest()`, never `==`, to prevent timing attacks.
- If any of these checks fail, return `("invalid", "", "")`.
- If the form and signature are correct but `now` is at or after the expiry, return `("expired", claim_id, decision)`.
- Otherwise return `("ok", claim_id, decision)`.

**FR4: Record the manager's decision atomically**  
`record_decision(conn, claim_id, new_status)` updates the claim only if its status is still `manager_review`. It runs one UPDATE that sets `status` to `new_status` and `decided_by` to `'manager'` WHERE `claim_id` matches and `status = 'manager_review'`. The UPDATE's row count says whether this click was first: return `True` if the row count is 1 or more, `False` if 0. The function does not commit; `approvals.py` manages the transaction.

## Guardrails

**G1: Links cannot be forged**  
Every token carries an HMAC-SHA256 signature made with a secret key that only the desk holds. Changing any character in the claim_id, decision or expiry breaks the signature, and `check_token()` returns `"invalid"`. Code enforces this by computing the signature over the first three parts of the token and comparing it with `hmac.compare_digest()`, which takes constant time regardless of how much of a forged signature matches.

**G2: Only the first decision counts**  
If the manager clicks a link twice, or clicks Approve and then Reject, the second click changes nothing, even if both requests arrive at the same moment. Code enforces this with one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`. Two simultaneous clicks cannot both succeed because the first one changes the status, so the second one's row count is 0.

**G3: The secret key never leaves approvals.py**  
The key is stored in `data/approval.key` (which is in `.gitignore`) and is never printed, logged, or committed to version control. `links.py` receives the key as a parameter but does not store or display it.

## How each requirement will be tested

**FR1:** `test_the_signature_is_hmac_sha256_in_hex()` calls `sign()` with a known payload and key and checks that the result is the expected 64-character hex string. It also checks that different payloads and different keys produce different signatures.

**FR2:** `test_a_good_link_works()` calls `make_token()` and checks that the result has the form `claim_id.decision.expires_at.signature` with exactly three dots. It passes the token to `check_token()`, which returns `"ok"`.

**FR3:** `test_a_changed_letter_is_refused()` changes one character in a valid token (in the signature, the decision, the claim_id, or the expiry) and checks that `check_token()` returns `("invalid", "", "")`. `test_a_link_signed_with_another_key_is_refused()` and `test_a_badly_formed_token_is_refused()` check other invalid cases. `test_an_expired_link_is_refused()` checks that a correctly signed token whose expiry has passed returns `("expired", claim_id, decision)`.

**FR4:** `test_the_first_click_records_the_decision()` calls `record_decision()` and checks that it returns `True` and that the claims table shows `status = "approved"` and `decided_by = "manager"`. `test_a_second_click_changes_nothing()` calls `record_decision()` twice with different statuses and checks that the second call returns `False` and the status is unchanged. `test_a_claim_that_is_not_waiting_is_never_changed()` checks that a claim with a different status is not updated.

**G1:** Enforced by FR3's tests: any changed character, wrong key, or bad form is refused.

**G2:** Enforced by FR4's tests: the second click returns `False` and the status is unchanged.

**G3:** Verified manually: the key check on staged files (`git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`) finds nothing, and `git check-ignore data/approval.key` confirms it's ignored.
