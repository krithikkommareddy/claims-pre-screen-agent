# from typing import Any, Dict, List
# from app.code_reference import (
#     VALID_CPT_CODES,
#     VALID_ICD10_CODES,
#     CPT_RETIRED_MAPPING,
#     VALID_HCPCS_CODES,
# )

# Issue = Dict[str, Any]
# ValidationResult = Dict[str, Any]


# def _has_errors(issues: List[Issue]) -> bool:
#     """Return True if any issue is an 'error'."""
#     return any(issue.get("severity") == "error" for issue in issues)


# def _summarize_issues(
#     claim_id: str,
#     standard_issues: List[Issue],
#     plan_issues: List[Issue]
# ) -> str:
#     """Create a simple natural-language summary for the user."""
#     if not standard_issues and not plan_issues:
#         return f"Claim {claim_id} looks clean based on current standard and plan-specific checks."

#     parts: List[str] = [f"Claim {claim_id} has some potential issues:"]

#     if standard_issues:
#         parts.append(f"- Standard checks found {len(standard_issues)} issue(s).")
#     if plan_issues:
#         parts.append(f"- Plan-specific checks found {len(plan_issues)} issue(s).")

#     # Brief detail on top 2–3 issues
#     combined = standard_issues + plan_issues
#     top_n = combined[:3]
#     for issue in top_n:
#         src = issue.get("source", "unknown")
#         msg = issue.get("message", "").rstrip(".")
#         parts.append(f"  - [{src}] {msg}.")

#     parts.append("Please review these before submitting to the payer.")
#     return "\n".join(parts)


# def _check_standard_rules(claim: Dict[str, Any]) -> List[Issue]:
#     """
#     Apply payer-agnostic / universal checks.
#     For now we keep it simple and extend later.
#     """
#     issues: List[Issue] = []

#     claim_id = claim.get("claim_id", "UNKNOWN")

#     # Basic required sections
#     if "patient" not in claim:
#         issues.append({
#             "severity": "error",
#             "code": "MISSING_PATIENT",
#             "field": "patient",
#             "message": "Patient information is missing.",
#             "suggested_fix": "Ensure patient demographics (age, sex, DOB) are populated.",
#             "source": "standard"
#         })

#     if "payer" not in claim:
#         issues.append({
#             "severity": "error",
#             "code": "MISSING_PAYER",
#             "field": "payer",
#             "message": "Payer information is missing.",
#             "suggested_fix": "Include payer name and plan details.",
#             "source": "standard"
#         })

#     if not claim.get("claim_lines"):
#         issues.append({
#             "severity": "error",
#             "code": "NO_LINES",
#             "field": "claim_lines",
#             "message": "Claim has no line items.",
#             "suggested_fix": "Add at least one claim line with CPT, quantity, and charge.",
#             "source": "standard"
#         })
#         # If there are no lines, further line checks don’t make sense
#         return issues

#     # Check each line for basic sanity
#     for line in claim.get("claim_lines", []):
#         ln = line.get("line_number", "UNKNOWN")

#         cpt = line.get("cpt")
#         if not cpt:
#             issues.append({
#                 "severity": "error",
#                 "code": "MISSING_CPT",
#                 "field": f"claim_lines[{ln}].cpt",
#                 "message": f"Line {ln} is missing a CPT code.",
#                 "suggested_fix": "Fill in the appropriate CPT/HCPCS code for this service.",
#                 "source": "standard"
#             })

#         qty = line.get("quantity", 0)
#         if qty is None or qty <= 0:
#             issues.append({
#                 "severity": "error",
#                 "code": "INVALID_QUANTITY",
#                 "field": f"claim_lines[{ln}].quantity",
#                 "message": f"Line {ln} has an invalid quantity: {qty}.",
#                 "suggested_fix": "Set quantity to a positive number (e.g., 1).",
#                 "source": "standard"
#             })

#         charge = line.get("charge_amount", 0)
#         if charge is None or charge < 0:
#             issues.append({
#                 "severity": "error",
#                 "code": "INVALID_CHARGE",
#                 "field": f"claim_lines[{ln}].charge_amount",
#                 "message": f"Line {ln} has an invalid charge amount: {charge}.",
#                 "suggested_fix": "Verify the charge and ensure it is non-negative.",
#                 "source": "standard"
#             })

#     # Simple diagnosis presence check
#     dx_codes = claim.get("diagnosis_codes") or []
#     if not dx_codes:
#         issues.append({
#             "severity": "error",
#             "code": "NO_DIAGNOSIS",
#             "field": "diagnosis_codes",
#             "message": "No diagnosis codes are present on the claim.",
#             "suggested_fix": "Add at least one ICD diagnosis code that supports the services.",
#             "source": "standard"
#         })

#     return issues


# def _check_plan_specific_rules(claim: Dict[str, Any]) -> List[Issue]:
#     """
#     Apply plan-specific rules based on payer/plan_code.
#     This is where we model things like:
#     - HMO requiring referral
#     - Specific plan requiring modifier 25 with same-day E/M + procedure
#     """
#     issues: List[Issue] = []

#     payer = claim.get("payer", {})
#     plan_code = payer.get("plan_code")
#     payer_name = payer.get("name", "")

#     # Example rule: Evergreen HMO requires referral for specialist visits
#     if plan_code == "EVG-HMO-101":
#         if not claim.get("referral_id"):
#             issues.append({
#                 "severity": "error",
#                 "code": "MISSING_REFERRAL",
#                 "field": "referral_id",
#                 "message": "Evergreen HMO often requires a referral for specialist visits.",
#                 "suggested_fix": "Ensure a valid referral ID is captured for this HMO plan.",
#                 "source": "plan_specific"
#             })

#         # Example: for this plan, if E/M and 93000 on same day, expect modifier -25 on E/M
#         lines = claim.get("claim_lines", [])
#         has_em = False
#         em_line_needs_25 = None
#         has_ekg = False

#         for line in lines:
#             cpt = (line.get("cpt") or "").strip()
#             modifiers = line.get("modifiers") or []

#             # Simplified check: outpatient E/M codes (99212–99215 etc.)
#             if cpt.startswith("9921") or cpt.startswith("9920"):
#                 has_em = True
#                 if "25" not in modifiers:
#                     em_line_needs_25 = line

#             if cpt == "93000":
#                 has_ekg = True

#         if has_em and has_ekg and em_line_needs_25 is not None:
#             ln = em_line_needs_25.get("line_number", "UNKNOWN")
#             issues.append({
#                 "severity": "warning",
#                 "code": "MISSING_MOD_25",
#                 "field": f"claim_lines[{ln}].modifiers",
#                 "message": "For Evergreen HMO, E/M with same-day EKG is often denied or bundled if modifier -25 is not present.",
#                 "suggested_fix": "If documentation supports a significant, separately identifiable E/M service, add modifier -25 to the E/M line.",
#                 "source": "plan_specific"
#             })

#     # Placeholder: future plan-specific rules can go here (for other plan_code values)

#     return issues


# def validate_claim(claim: Dict[str, Any]) -> ValidationResult:
#     """
#     Main entry point:
#     - Runs standard + plan-specific checks
#     - Computes qualification flags
#     - Returns a unified validation result that our agent / LLM can later wrap.
#     """
#     claim_id = claim.get("claim_id", "UNKNOWN")

#     standard_issues = _check_standard_rules(claim)
#     plan_issues = _check_plan_specific_rules(claim)

#     qualified_standard = not _has_errors(standard_issues)
#     qualified_plan = not _has_errors(plan_issues)

#     if qualified_standard and qualified_plan:
#         overall_status = "clean"
#     elif not qualified_standard and not qualified_plan:
#         overall_status = "high_risk_denial"
#     else:
#         overall_status = "needs_review"

#     summary = _summarize_issues(
#         claim_id=claim_id,
#         standard_issues=standard_issues,
#         plan_issues=plan_issues,
#     )

#     return {
#         "claim_id": claim_id,
#         "qualified_standard": qualified_standard,
#         "qualified_plan": qualified_plan,
#         "overall_status": overall_status,
#         "standard_issues": standard_issues,
#         "plan_issues": plan_issues,
#         "natural_language_summary": summary,
#     }

from typing import Any, Dict, List
from app.code_reference import (
    VALID_CPT_CODES,
    VALID_ICD10_CODES,
    CPT_RETIRED_MAPPING,
    VALID_HCPCS_CODES,
    PRIOR_AUTH_REQUIRED_CPTS,
)

Issue = Dict[str, Any]
ValidationResult = Dict[str, Any]


def _has_errors(issues: List[Issue]) -> bool:
    return any(issue.get("severity") == "error" for issue in issues)


def _summarize_issues(
    claim_id: str,
    standard_issues: List[Issue],
    plan_issues: List[Issue],
) -> str:
    if not standard_issues and not plan_issues:
        return (
            f"Claim {claim_id} looks clean based on current standard and "
            f"plan-specific checks."
        )

    parts: List[str] = [f"Claim {claim_id} has some potential issues:"]

    if standard_issues:
        parts.append(f"- Standard checks found {len(standard_issues)} issue(s).")
    if plan_issues:
        parts.append(f"- Plan-specific checks found {len(plan_issues)} issue(s).")

    combined = standard_issues + plan_issues
    top_n = combined[:3]

    for issue in top_n:
        src = issue.get("source", "unknown")
        msg = (issue.get("message") or "").rstrip(".")
        parts.append(f"  - [{src}] {msg}.")

    parts.append("Please review these before submitting to the payer.")
    return "\n".join(parts)


def _check_standard_rules(claim: Dict[str, Any]) -> List[Issue]:
    issues: List[Issue] = []

    if "patient" not in claim:
        issues.append({
            "severity": "error",
            "code": "MISSING_PATIENT",
            "field": "patient",
            "message": "Patient information is missing.",
            "suggested_fix": (
                "Ensure patient demographics (age, sex, and date of birth) are populated."
            ),
            "source": "standard",
        })

    if "payer" not in claim:
        issues.append({
            "severity": "error",
            "code": "MISSING_PAYER",
            "field": "payer",
            "message": "Payer information is missing.",
            "suggested_fix": "Include payer name and plan details.",
            "source": "standard",
        })

    claim_lines = claim.get("claim_lines") or []
    if not claim_lines:
        issues.append({
            "severity": "error",
            "code": "NO_LINES",
            "field": "claim_lines",
            "message": "Claim has no line items.",
            "suggested_fix": (
                "Add at least one claim line with CPT/HCPCS, quantity, and charge."
            ),
            "source": "standard",
        })
        return issues

    for line in claim_lines:
        ln = line.get("line_number", "UNKNOWN")

        cpt = line.get("cpt")
        if not cpt:
            issues.append({
                "severity": "error",
                "code": "MISSING_CPT",
                "field": f"claim_lines[{ln}].cpt",
                "message": f"Line {ln} is missing a CPT/HCPCS code.",
                "suggested_fix": (
                    "Fill in the appropriate CPT or HCPCS code for this service."
                ),
                "source": "standard",
            })
        else:
            cpt_str = str(cpt).strip()

            if cpt_str in CPT_RETIRED_MAPPING:
                new_code = CPT_RETIRED_MAPPING[cpt_str]
                issues.append({
                    "severity": "warning",
                    "code": "RETIRED_CPT_CODE",
                    "field": f"claim_lines[{ln}].cpt",
                    "message": (
                        f"CPT {cpt_str} appears to be retired and may no longer "
                        "be accepted by many payers."
                    ),
                    "suggested_fix": (
                        f"Consider using CPT {new_code} if clinically appropriate."
                    ),
                    "source": "standard",
                })
            else:
                is_hcpcs = cpt_str[0].isalpha()

                if is_hcpcs:
                    if VALID_HCPCS_CODES and cpt_str not in VALID_HCPCS_CODES:
                        issues.append({
                            "severity": "warning",
                            "code": "UNKNOWN_HCPCS_CODE",
                            "field": f"claim_lines[{ln}].cpt",
                            "message": (
                                f"HCPCS code {cpt_str} is not recognized in the "
                                "current demo reference set."
                            ),
                            "suggested_fix": (
                                "Verify that this is a valid HCPCS Level II code "
                                "for the date of service."
                            ),
                            "source": "standard",
                        })
                else:
                    if VALID_CPT_CODES and cpt_str not in VALID_CPT_CODES:
                        issues.append({
                            "severity": "warning",
                            "code": "UNKNOWN_CPT_CODE",
                            "field": f"claim_lines[{ln}].cpt",
                            "message": (
                                f"CPT code {cpt_str} is not recognized in the "
                                "current demo CPT reference set."
                            ),
                            "suggested_fix": (
                                "Confirm that this is a valid, active CPT code "
                                "for the billed service."
                            ),
                            "source": "standard",
                        })

            # prior auth hint
            if cpt:
                cpt_str = str(cpt).strip()
                if (
                    PRIOR_AUTH_REQUIRED_CPTS
                    and cpt_str in PRIOR_AUTH_REQUIRED_CPTS
                    and not claim.get("prior_auth_number")
                ):
                    issues.append({
                        "severity": "warning",
                        "code": "MISSING_PRIOR_AUTH",
                        "field": "prior_auth_number",
                        "message": (
                            f"CPT {cpt_str} often requires prior authorization for "
                            "many payers, but no prior_auth_number is present."
                        ),
                        "suggested_fix": (
                            "Confirm whether prior authorization is required for this "
                            "service under the patient's plan. If so, add the "
                            "authorization number or obtain authorization before "
                            "submission."
                        ),
                        "source": "standard",
                    })

        qty = line.get("quantity")
        if qty is None or qty <= 0:
            issues.append({
                "severity": "error",
                "code": "INVALID_QUANTITY",
                "field": f"claim_lines[{ln}].quantity",
                "message": f"Line {ln} has an invalid quantity: {qty}.",
                "suggested_fix": "Set quantity to a positive integer (e.g., 1).",
                "source": "standard",
            })

        charge = line.get("charge_amount")
        if charge is None or charge < 0:
            issues.append({
                "severity": "error",
                "code": "INVALID_CHARGE",
                "field": f"claim_lines[{ln}].charge_amount",
                "message": f"Line {ln} has an invalid charge amount: {charge}.",
                "suggested_fix": "Verify the billed charge and ensure it is non-negative.",
                "source": "standard",
            })

    dx_list = claim.get("diagnosis_codes") or []
    if not dx_list:
        issues.append({
            "severity": "error",
            "code": "NO_DIAGNOSIS",
            "field": "diagnosis_codes",
            "message": "No diagnosis codes were provided for this claim.",
            "suggested_fix": "Add at least one ICD-10 diagnosis code.",
            "source": "standard",
        })
    else:
        for dx in dx_list:
            if not dx:
                continue
            dx_str = str(dx).strip()

            if VALID_ICD10_CODES and dx_str not in VALID_ICD10_CODES:
                issues.append({
                    "severity": "warning",
                    "code": "UNKNOWN_DIAGNOSIS_CODE",
                    "field": "diagnosis_codes",
                    "message": (
                        f"Diagnosis code {dx_str} is not recognized in the "
                        "demo ICD-10 reference set."
                    ),
                    "suggested_fix": (
                        "Confirm that this is a valid ICD-10-CM diagnosis code."
                    ),
                    "source": "standard",
                })

    return issues


def _check_plan_specific_rules(claim: Dict[str, Any]) -> List[Issue]:
    issues: List[Issue] = []

    payer = claim.get("payer", {})
    plan_code = payer.get("plan_code")

    if plan_code == "EVG-HMO-101":
        if not claim.get("referral_id"):
            issues.append({
                "severity": "error",
                "code": "MISSING_REFERRAL",
                "field": "referral_id",
                "message": (
                    "Evergreen HMO typically requires a referral for specialist visits."
                ),
                "suggested_fix": (
                    "Ensure a valid referral ID is recorded for this HMO plan."
                ),
                "source": "plan_specific",
            })

        lines = claim.get("claim_lines", [])
        has_em = False
        em_line_needs_25 = None
        has_ekg = False

        for line in lines:
            cpt = (line.get("cpt") or "").strip()
            modifiers = line.get("modifiers") or []

            if cpt.startswith("9921") or cpt.startswith("9920"):
                has_em = True
                if "25" not in modifiers:
                    em_line_needs_25 = line

            if cpt == "93000":
                has_ekg = True

        if has_em and has_ekg and em_line_needs_25:
            ln = em_line_needs_25.get("line_number", "UNKNOWN")
            issues.append({
                "severity": "warning",
                "code": "MISSING_MOD_25",
                "field": f"claim_lines[{ln}].modifiers",
                "message": (
                    "For Evergreen HMO, same-day E/M + EKG is often denied "
                    "unless modifier -25 is applied to the E/M service."
                ),
                "suggested_fix": (
                    "If documentation supports a significant, separately "
                    "identifiable E/M service, add modifier -25."
                ),
                "source": "plan_specific",
            })

    return issues


def validate_claim(claim: Dict[str, Any]) -> ValidationResult:
    claim_id = claim.get("claim_id", "UNKNOWN")

    standard_issues = _check_standard_rules(claim)
    plan_issues = _check_plan_specific_rules(claim)

    qualified_standard = not _has_errors(standard_issues)
    qualified_plan = not _has_errors(plan_issues)

    if qualified_standard and qualified_plan:
        overall_status = "clean"
    elif not qualified_standard and not qualified_plan:
        overall_status = "high_risk_denial"
    else:
        overall_status = "needs_review"

    summary = _summarize_issues(
        claim_id,
        standard_issues,
        plan_issues,
    )

    return {
        "claim_id": claim_id,
        "qualified_standard": qualified_standard,
        "qualified_plan": qualified_plan,
        "overall_status": overall_status,
        "standard_issues": standard_issues,
        "plan_issues": plan_issues,
        "natural_language_summary": summary,
    }

