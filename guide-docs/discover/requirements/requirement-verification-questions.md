# Requirement Verification Questions: Module 4

## Question 1: Date comparison boundary
When checking if a claim is exactly 30 days old, which way should it be tested?
- A) Expense 30 days before today passes, 31 days before fails ✓ **[Recommended: matches the docstring "30 days passes, 31 fails"]**
- B) Expense more than 30 days before today fails
- C) Calculate age as `(today - expense_date).days` and pass if `<= 30`
- D) Other (please describe)

[Answer]: A) Expense 30 days before today passes, 31 days before fails

## Question 2: Vendor normalization
When normalizing vendors for duplicate detection, what level of transformation should we apply?
- A) Convert to lowercase and collapse all runs of whitespace to single spaces ✓ **[Recommended: handles "Cafe  Aroma" = "CAFE AROMA"]**
- B) Also remove punctuation and special characters
- C) Only lowercase, keep spacing as-is
- D) Other (please describe)

[Answer]: Change both names to capitals and remove extra spaces before comparing them. Build a set of (vendor, date) pairs once from the earlier claims, and look each new claim up in it.

## Question 3: Order of refusal precedence
If a claim violates both FIN-003 (deadline) and FIN-008 (duplicate), which rule should decide_by report?
- A) FIN-008 always wins ✓ **[Recommended: test_a_duplicate_wins_over_the_deadline shows this]**
- B) FIN-003 wins because it comes first in the check order
- C) Report both
- D) Other (please describe)

[Answer]: record all three checks. If a claim is both a duplicate and late, refuse it under FIN-008.

## Question 4: Empty or missing grade handling
If the employee's grade is an empty string "", what should happen?
- A) manager_review because no limit is known for this grade ✓ **[Recommended: "anything not clearly fine goes to manager_review"]**
- B) refused because we can't verify the limit
- C) approved with grade "1" as a default
- D) Other (please describe)

[Answer]: A) manager_review because no limit is known for this grade

## Question 5: Exact limit boundary
If the amount equals the meal limit exactly, should it pass?
- A) Yes, "at or under" means amount <= limit ✓ **[Recommended: test shows ₹2500 for grade 3 passes]**
- B) No, only strictly under the limit
- C) manager_review for exact matches
- D) Other (please describe)

[Answer]: A) Yes, "at or under" means amount <= limit

## Question 6: Date string format
The expense_date arrives as a string "YYYY-MM-DD". Should we validate the format or assume it's correct?
- A) Assume correct and parse directly with date.fromisoformat() ✓ **[Recommended: tests use valid strings]**
- B) Validate format with regex first
- C) Catch exceptions and send to manager_review
- D) Other (please describe)

[Answer]: Compare dates as dates (`datetime.date`), never as text.

---

## Assumptions

1. **Pure function**: `decide_claim()` has no side effects and depends only on its arguments, making it deterministic and easy to test.

2. **Earlier claims format**: Each entry in `earlier_claims` has at least "vendor" and "expense_date" keys, as shown in the test file.

3. **Rules dictionary shape**: The `rules` parameter follows the exact structure `{"meal_limit": {"1": float, "2": float, "3": float}, "max_age_days": int}`.

4. **Checks order matters**: The three checks appear in the result in the order FIN-001, FIN-003, FIN-008, as the first test verifies.

5. **Decision priority**: If any rule refuses, that refusal stands. If all pass, it's approved. If some pass but others go to manager review (like over-limit), it's manager_review.

6. **Vendor matching is case-insensitive and whitespace-normalized**: This protects against trivial variations like "CAFE AROMA" vs "Cafe  Aroma " being treated as different vendors.
