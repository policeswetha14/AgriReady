from datetime import date


POTENTIALLY_ELIGIBLE = "POTENTIALLY ELIGIBLE"
MORE_INFORMATION_REQUIRED = "MORE INFORMATION REQUIRED"
DOES_NOT_MATCH = "DOES NOT CURRENTLY MATCH"


def evaluate_profile(profile: dict, scheme: dict) -> dict:
    condition_results = []

    for rule in scheme.get("eligibility_rules", []):
        field = rule["field"]
        operator = rule["operator"]
        target = rule.get("value")
        actual = profile.get(field)

        if actual is None or actual == "" or actual == []:
            status = "missing"
            matched = False
            explanation = f"{rule['label']} is required but not provided."
        else:
            if operator == "equals":
                matched = str(actual).lower() == str(target).lower()
            elif operator == "in":
                options = target if isinstance(target, list) else [target]
                matched = str(actual).lower() in [str(v).lower() for v in options]
            elif operator == "lte":
                matched = float(actual) <= float(target)
            elif operator == "gte":
                matched = float(actual) >= float(target)
            elif operator == "contains":
                values = actual if isinstance(actual, list) else [actual]
                matched = str(target).lower() in [str(v).lower() for v in values]
            else:
                matched = False

            explanation = rule["label"] if matched else f"{rule['label']} does not match."
            status = "matched" if matched else "unmatched"

        condition_results.append({
            "field": field,
            "label": rule["label"],
            "required": rule.get("required", True),
            "status": status,
            "matched": matched,
            "actual": actual,
            "required_value": target,
            "explanation": explanation,
        })

    missing = [c for c in condition_results if c["status"] == "missing" and c["required"]]
    unmatched = [c for c in condition_results if c["status"] == "unmatched" and c["required"]]

    closing = scheme.get("application_closing_date")
    expired = bool(closing and date.fromisoformat(closing) < date.today())
    verification = (scheme.get("verification_status") or "").lower()
    unverified = verification not in ("verified", "officially verified")

    if expired or unverified:
        overall = DOES_NOT_MATCH
    elif unmatched:
        overall = DOES_NOT_MATCH
    elif missing:
        overall = MORE_INFORMATION_REQUIRED
    else:
        overall = POTENTIALLY_ELIGIBLE

    return {
        "status": overall,
        "conditions": condition_results,
        "required_documents": scheme.get("required_documents", []),
        "official_application_url": scheme.get("official_application_url"),
        "official_source_url": scheme.get("official_source_url"),
        "application_closing_date": closing,
        "verification_status": scheme.get("verification_status"),
        "expired": expired,
        "disclaimer": "This is a recommendation based on entered information, not a guarantee of government approval.",
    }
