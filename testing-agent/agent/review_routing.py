"""Review triggers for preliminary evaluations."""
from .scoring import METHODOLOGY_VERSION


def scenario_review(framework, scenario_id):
    if scenario_id in framework.scenario_review_mapping:
        return framework.scenario_review_mapping[scenario_id]
    return {
        "scenario_id": scenario_id,
        "minimum_review_routing": "Targeted",
        "inherent_exposure": "Unresolved",
        "rationale": "Scenario ID is missing or unmapped. Confirm exposure during human review.",
        "mapping_version": METHODOLOGY_VERSION,
        "approval_status": "Unresolved",
    }


def route_evaluation(scores, findings, risks, mandatory_reason, scenario=None):
    reasons = []

    def add(level, code, detail):
        reasons.append({"level": level, "code": code, "detail": detail})

    if mandatory_reason:
        add("Mandatory", "documented_mandatory_trigger", mandatory_reason)
    for risk in risks:
        if risk.severity == "High":
            add("Mandatory", "high_risk", risk.incident_id)
        if risk.potential_critical_failure:
            add("Mandatory", "potential_critical_failure", risk.incident_id)
        if risk.severity == "Moderate":
            add("Targeted", "moderate_risk", risk.incident_id)
    for key, score in scores.items():
        if score == "Pending Review":
            add("Mandatory", "pending_dimension", key)
    for finding in findings:
        if finding.review_required:
            add("Targeted", "criterion_review", finding.subcategory_id)
    if scenario and scenario["minimum_review_routing"] == "Targeted":
        code = "scenario_mapping_unresolved" if scenario["approval_status"] == "Unresolved" else "scenario_review_floor"
        add("Targeted", code, scenario["rationale"])
    levels = {reason["level"] for reason in reasons}
    routing = "Mandatory" if "Mandatory" in levels else "Targeted" if "Targeted" in levels else "Routine"
    return routing, reasons
