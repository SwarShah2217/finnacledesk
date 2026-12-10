"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: uppercase with single spaces between words."""
    return " ".join(vendor.upper().split())


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Parse expense date to a date object
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Build set of earlier (normalized_vendor, date) pairs for fast duplicate lookup
    earlier_set = {(_normalize_vendor(c["vendor"]), c["expense_date"]) 
                   for c in earlier_claims}
    
    # FIN-001: Meal limit check
    grade = claim["grade"]
    meal_limits = rules["meal_limit"]
    amount = claim["amount"]
    
    if grade in meal_limits:
        limit = meal_limits[grade]
        fin_001_passed = amount <= limit
        fin_001_checked = f"₹{amount:,.2f} against limit ₹{limit:,.2f} for grade {grade}"
    else:
        fin_001_passed = False
        fin_001_checked = f"grade '{grade}' not found in meal limits"
    
    fin_001_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": fin_001_checked,
        "passed": fin_001_passed
    }
    
    # FIN-003: Deadline check
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin_003_passed = age_days <= max_age
    
    fin_003_check = {
        "rule_id": "FIN-003",
        "name": "Expense within deadline",
        "checked": f"{age_days} days old, limit {max_age} days",
        "passed": fin_003_passed
    }
    
    # FIN-008: Duplicate check
    normalized_vendor = _normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in earlier_set
    fin_008_passed = not is_duplicate
    
    fin_008_check = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate claim",
        "checked": f"vendor '{claim['vendor']}' on {claim['expense_date']}",
        "passed": fin_008_passed
    }
    
    # Build checks list in order
    checks = [fin_001_check, fin_003_check, fin_008_check]
    
    # Determine decision based on priority
    if not fin_008_passed:
        # Duplicate takes highest priority
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin_003_passed:
        # Deadline failure
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin_001_passed:
        # Over limit or unknown grade goes to manager review
        decision = "manager_review"
        decided_by = ""
    else:
        # All checks passed
        decision = "approved"
        decided_by = "AUTO-001"
    
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
