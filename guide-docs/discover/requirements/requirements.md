# Requirements: Module 4 - Claim Decision in Code

## Goal

Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or escalate expense claims using three finance rules applied in plain Python code. The function must be pure (no AI, files, database, or clock) so its behavior is predictable and testable, ensuring that claims are decided on facts that cannot be manipulated by prompt injection or adversarial input.

## Functional Requirements

### FR1: Apply three rules in order
The function checks FIN-001 (meal limit by grade), FIN-003 (30-day deadline), and FIN-008 (duplicate detection), in that sequence. Each check is recorded with what was compared and whether it passed.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved` verifies all three checks appear in order and all pass for an approved claim.

### FR2: Meal limit by grade (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. Grade "1" allows ₹1,500, grade "2" allows ₹2,000, and grade "3" allows ₹2,500. If the grade is empty or not on the rule card, the check fails and the claim goes to manager review.

**Test:** `test_exactly_at_the_meal_limit_passes` shows ₹2,500 passes for grade "3". `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` shows ₹2,501 goes to manager review. `test_no_known_limit_for_the_grade_goes_to_the_manager` shows an empty grade goes to manager review.

### FR3: 30-day deadline (FIN-003)
The expense date must be at most 30 days before today. An expense exactly 30 days old passes; 31 days old is refused under FIN-003.

**Test:** `test_thirty_days_old_passes` and `test_thirty_one_days_old_is_refused_by_fin_003` verify the boundary.

### FR4: Duplicate detection (FIN-008)
If an earlier claim has the same vendor and expense date, the new claim is refused under FIN-008. Vendor names match ignoring case and extra whitespace: "Cafe  Aroma" matches "CAFE AROMA". A set of normalized (vendor, date) pairs is built once from `earlier_claims` for fast lookup.

**Test:** `test_a_duplicate_is_refused_by_fin_008` shows "Cafe  Aroma " on 2026-12-07 refused when earlier_claims has "CAFE AROMA" on the same date. `test_same_vendor_on_another_day_is_not_a_duplicate` shows different dates are not duplicates.

### FR5: Decision priority
- **Refused:** If FIN-008 (duplicate) fails, refuse under FIN-008 regardless of other checks. Otherwise, if FIN-003 (deadline) fails, refuse under FIN-003.
- **Approved:** Only if all three checks pass, return "approved" with decided_by "AUTO-001".
- **Manager review:** Anything else (over limit, unknown grade) goes to "manager_review" with empty decided_by, never to approval.

**Test:** `test_a_duplicate_wins_over_the_deadline` shows FIN-008 takes precedence over FIN-003.

### FR6: Date comparison as dates, not text
Parse expense_date with `date.fromisoformat()` and compare as `datetime.date` objects to calculate age in days.

**Test:** All tests pass date strings in "YYYY-MM-DD" format and expect correct age calculations.

## Guardrails

**G1: Pure function - no external dependencies**
`decide_claim()` has no AI calls, file access, database queries, or system clock. All inputs arrive as arguments. This makes the function deterministic: the same inputs always produce the same output, which is essential for testing and for preventing adversarial manipulation.

**Enforcement:** The function signature requires all data as parameters. Tests run without keys, files, or database setup.

**G2: Fail safe - anything unclear goes to a person**
If a grade has no known limit, or any other unexpected condition arises, the claim goes to manager review, never to automatic approval. Only claims that clearly pass all three rules are approved.

**Enforcement:** The logic checks for the grade in `rules["meal_limit"]` and sends to manager review if not found. The decision logic only sets "approved" when all checks pass.

**G3: Duplicate detection is fast and consistent**
Normalize vendor names to uppercase with single spaces before comparison. Build the set of earlier (vendor, date) pairs once, so each lookup is O(1) regardless of claim history size.

**Enforcement:** Use a set comprehension or similar to build `{(normalize(vendor), date), ...}` from `earlier_claims`, then check membership with `in`.

## Summary

This module implements the three finance rules in a pure Python function that returns a structured decision. The code cannot be fooled by prompt injection or adversarial receipt text because it operates only on the structured data it receives. The function is designed to fail safe: when in doubt, escalate to a person.
