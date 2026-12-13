"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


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
    # Helper function to normalize vendor names
    def _normalize_vendor(vendor: str) -> str:
        """Lowercase and collapse multiple spaces to one."""
        return " ".join((vendor or "").strip().split()).lower()
    
    # Parse expense date from string to date object
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Build duplicate detection set: (normalized_vendor, date) tuples
    duplicate_set = {
        (_normalize_vendor(earlier["vendor"]), earlier["expense_date"])
        for earlier in earlier_claims
    }
    
    # List to collect all three checks
    checks = []
    
    # Check FIN-001: Meal limit for grade
    grade = claim["grade"]
    amount = claim["amount"]
    limit = rules["meal_limit"].get(grade)
    
    if limit is not None:
        fin001_passed = amount <= limit
        checked_str = f"{amount} against limit of {limit} for grade {grade}"
    else:
        fin001_passed = False
        checked_str = f"grade {grade!r} not in meal limits" if grade else "no grade provided"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit",
        "checked": checked_str,
        "passed": fin001_passed
    })
    
    # Check FIN-003: 30-day deadline
    age_days = (today - expense_date).days
    max_age_days = rules["max_age_days"]
    fin003_passed = age_days <= max_age_days
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "30-day deadline",
        "checked": f"{age_days} days old (expense date {claim['expense_date']}, today {today})",
        "passed": fin003_passed
    })
    
    # Check FIN-008: No duplicate
    normalized_vendor = _normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in duplicate_set
    fin008_passed = not is_duplicate
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "No duplicate",
        "checked": f"vendor '{claim['vendor']}' on {claim['expense_date']}" + 
                   (" matches earlier claim" if is_duplicate else " is unique"),
        "passed": fin008_passed
    })
    
    # Determine final decision based on check results
    # Priority: FIN-008 (duplicate) > FIN-003 (deadline) > FIN-001 (limit) or unknown grade
    
    if not fin008_passed:
        # Duplicate takes precedence
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        # Deadline failure
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_passed or limit is None:
        # Over limit or unknown grade -> manager review
        decision = "manager_review"
        decided_by = ""
    else:
        # All three passed
        decision = "approved"
        decided_by = "AUTO-001"
    
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
