import json
from pathlib import Path

from app.claim_validator import validate_claim


DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def load_claim(filename: str) -> dict:
    path = DATA_DIR / filename
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def test_clean_claim_is_marked_clean():
    """The clean example should have no issues and overall_status == 'clean'."""
    claim = load_claim("claim_example_clean.json")

    result = validate_claim(claim)

    assert result["claim_id"] == "CLM-001"
    assert result["overall_status"] == "clean"
    assert result["qualified_standard"] is True
    assert result["qualified_plan"] is True
    assert result["standard_issues"] == []
    assert result["plan_issues"] == []


def test_evergreen_hmo_claim_has_plan_specific_issues():
    """
    The Evergreen HMO example should:
    - pass standard checks
    - FAIL plan checks due to missing referral (error)
    - include a warning about missing modifier 25 on the E/M line
    """
    claim = load_claim("claim_example_with_issues.json")

    result = validate_claim(claim)

    assert result["claim_id"] == "CLM-002"
    # Could be "needs_review" or "high_risk_denial" depending on how we interpret
    assert result["overall_status"] in {"needs_review", "high_risk_denial"}

    # Standard checks should pass
    assert result["qualified_standard"] is True

    # Plan-specific checks should fail (because of missing referral error)
    assert result["qualified_plan"] is False

    plan_issues = result["plan_issues"]

    # Check for missing referral error
    missing_referral = [
        issue for issue in plan_issues
        if issue.get("code") == "MISSING_REFERRAL"
    ]
    assert len(missing_referral) == 1
    assert missing_referral[0]["severity"] == "error"

    # Check for missing mod 25 warning
    missing_mod25 = [
        issue for issue in plan_issues
        if issue.get("code") == "MISSING_MOD_25"
    ]
    assert len(missing_mod25) == 1
    assert missing_mod25[0]["severity"] == "warning"


def test_missing_patient_triggers_standard_error():
    """If the claim has no patient section, we should get a standard error."""
    claim = load_claim("claim_example_clean.json")
    # Remove patient block to simulate a bad claim
    claim.pop("patient", None)

    result = validate_claim(claim)

    assert result["qualified_standard"] is False
    assert result["overall_status"] in {"needs_review", "high_risk_denial"}

    standard_issues = result["standard_issues"]
    missing_patient = [
        issue for issue in standard_issues
        if issue.get("code") == "MISSING_PATIENT"
    ]
    assert len(missing_patient) == 1
    assert missing_patient[0]["severity"] == "error"