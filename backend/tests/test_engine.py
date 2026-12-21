from app.engine import POTENTIALLY_ELIGIBLE, MORE_INFORMATION_REQUIRED, DOES_NOT_MATCH, evaluate_profile


def base_scheme():
    return {
        "eligibility_rules": [
            {"field": "state", "operator": "in", "value": ["Tamil Nadu"], "label": "State", "required": True},
            {"field": "landholding_acres", "operator": "lte", "value": 5, "label": "Landholding", "required": True},
        ],
        "required_documents": ["Identity proof"],
        "verification_status": "Verified",
        "application_closing_date": "2099-12-31",
    }


def test_potentially_eligible():
    result = evaluate_profile({"state": "Tamil Nadu", "landholding_acres": 3}, base_scheme())
    assert result["status"] == POTENTIALLY_ELIGIBLE


def test_missing_data_is_not_match():
    result = evaluate_profile({"state": "Tamil Nadu"}, base_scheme())
    assert result["status"] == MORE_INFORMATION_REQUIRED


def test_unmet_mandatory_condition():
    result = evaluate_profile({"state": "Kerala", "landholding_acres": 3}, base_scheme())
    assert result["status"] == DOES_NOT_MATCH


def test_unverified_scheme_does_not_recommend():
    scheme = base_scheme()
    scheme["verification_status"] = "Requires verification"
    result = evaluate_profile({"state": "Tamil Nadu", "landholding_acres": 3}, scheme)
    assert result["status"] == DOES_NOT_MATCH
