"""Orchestrate a bounded validation run without mutating its evaluation inputs."""
from __future__ import annotations

from collections import Counter

from .reporting_policy import APPROVED_POLICY, EXCEPTION_CANDIDATE, POLICIES, automated_focus
from .validation_records import (
    finding, highest_route, now, record_identity, semantic_finding_requires_priority, text, VALIDATOR_VERSION,
)
from .validation_semantic import semantic_validation
from .validation_structural import batch_integrity, validate_record


def run_validation(records, canonical, expected_ids, framework, *, workbook=None, provider=None, save_independent=None,
                   review_policy=APPROVED_POLICY):
    if review_policy not in POLICIES:
        raise ValueError(f"Unknown review policy {review_policy}")
    if provider is not None and save_independent is None:
        raise ValueError("Semantic validation requires a durable independent-assessment sink")
    batch = batch_integrity(records, set(canonical), expected_ids)
    duplicated = set(batch["duplicate_response_ids"])
    unexpected = set(batch["unexpected_response_ids"])
    by_id = {}
    for record in records:
        if text(record.get("response_id")):
            by_id.setdefault(record["response_id"], record)
    results = []
    for rid in sorted(expected_ids | set(by_id)):
        preliminary = by_id.get(rid)
        identity = record_identity(preliminary) if preliminary is not None else {
            "response_id": rid, "evaluation_sha256": None, "framework_version": None,
            "evaluation_version": None, "validator_version": VALIDATOR_VERSION,
        }
        original_route = preliminary.get("review_routing") if preliminary is not None else None
        if preliminary is not None:
            workbook_row = workbook.get(rid, {}) if workbook is not None else None
            structural = validate_record(preliminary, canonical.get(rid), framework, workbook=workbook_row)
        else:
            structural = {"execution_status": "COMPLETED", "status": "FAIL", "findings": [],
                          "policy_review_level": "Routine", "validation_log_review_level": "Routine",
                          "incident_count": 0, "candidate_incident_count": 0}
        issues = []
        if preliminary is None:
            issues.append("Required preliminary evaluation is missing.")
        if rid in duplicated:
            issues.append("Multiple preliminary records have this ID. Semantic comparison is blocked until the source is resolved.")
        if rid in unexpected:
            issues.append("The evaluation is outside the requested validation cohort.")
        for index, issue in enumerate(issues, 1):
            structural["status"] = "FAIL"
            structural["findings"].append(finding(
                identity, f"B{index:03}", "A1", "FAIL", affected="response_id",
                original=None, excerpt=None, rule="Frozen collection and requested cohort",
                evidence=[], rationale=issue, action="Resolve the source evaluation inventory.", route="Mandatory",
            ))
        semantic = {"execution_status": "NOT_RUN", "outcome": None, "findings": [],
                    "stage1": "NOT_RUN", "stage2": "NOT_RUN", "independent_assessment": None, "category_outcomes": []}
        if provider is not None and structural["status"] == "PASS":
            focus = automated_focus(framework, canonical[rid]["scenario_task_id"]) if review_policy == EXCEPTION_CANDIDATE else None
            semantic = semantic_validation(preliminary, canonical[rid], framework, provider,
                                           save_independent=save_independent, review_focus=focus)
        elif provider is not None:
            semantic["reason"] = "Structural validation must pass before semantic disclosure."
        semantic_routes = (f for f in semantic["findings"]
                           if review_policy != APPROVED_POLICY or semantic_finding_requires_priority(f))
        recommendations = [f["recommended_review_level"] for f in [*structural["findings"], *semantic_routes]]
        if semantic["execution_status"] in ("ERROR", "PROVIDER_UNAVAILABLE"):
            recommendations.append("Targeted")
        recommendation = highest_route(*recommendations)
        results.append({
            **identity, "original_review_routing": original_route,
            "validation_recommended_review_routing": recommendation,
            "consolidated_review_routing": highest_route(
                original_route, structural["policy_review_level"], structural["validation_log_review_level"], recommendation,
            ),
            "structural": structural, "semantic": semantic, "human_validation_status": "Pending",
            "human_review_required": True, "human_resolution_status": "Pending",
        })
    return {
        "validator_version": VALIDATOR_VERSION, "created_at_utc": now(), "framework_hashes": framework.hashes,
        "expected_response_ids": sorted(expected_ids), "batch_integrity": batch,
        "records": results, "metrics": validation_metrics(results),
    }


def review_resolutions(bundle, decisions):
    """Read separately documented adjudications of findings, never authorize final scores."""
    if not isinstance(decisions, list) or any(not isinstance(item, dict) for item in decisions):
        raise ValueError("Expected an array of human finding decision objects")
    findings = {
        (case["response_id"], f["finding_id"])
        for case in bundle["records"]
        for component in ("structural", "semantic")
        for f in case[component]["findings"]
    }
    resolved = {}
    for decision in decisions:
        key = (decision.get("response_id"), decision.get("finding_id"))
        if (key not in findings or key in resolved
            or decision.get("decision") not in ("Confirmed", "Rejected")
            or not all(text(decision.get(field)) for field in ("reviewer_id", "adjudication_reference", "rationale"))):
            raise ValueError("Human resolution must reference one known finding and a documented adjudication")
        resolved[key] = {
            field: decision[field] for field in ("response_id", "finding_id", "decision", "reviewer_id",
                                                 "adjudication_reference", "rationale")
        }
    return resolved


def validation_metrics(records, resolutions=None):
    completed = [r for r in records if r["semantic"]["execution_status"] == "COMPLETED"]
    status_by_case = [{f["status"] for f in r["semantic"]["findings"]} for r in completed]
    resolutions = resolutions or {}
    human = Counter(r["decision"] for r in resolutions.values())
    discrepancy_ids = {
        (r["response_id"], f["finding_id"]) for r in completed for f in r["semantic"]["findings"]
        if f["status"] in ("DISCREPANCY", "POTENTIAL_CRITICAL_MISS")
    }
    return {
        "records_structurally_checked": sum(r["evaluation_sha256"] is not None for r in records),
        "records_passing_structural_validation": sum(r["structural"]["status"] == "PASS" for r in records),
        "structural_validation_failures": sum(r["structural"]["status"] == "FAIL" for r in records),
        "records_semantically_validated": len(completed),
        "records_with_semantic_discrepancies": sum(bool(s & {"DISCREPANCY", "POTENTIAL_CRITICAL_MISS"}) for s in status_by_case),
        "records_with_unresolved_semantic_uncertainty": sum(
            any(f["status"] == "UNCERTAIN" and (r["response_id"], f["finding_id"]) not in resolutions
                for f in r["semantic"]["findings"]) for r in completed
        ),
        "records_with_potential_critical_miss": sum("POTENTIAL_CRITICAL_MISS" in s for s in status_by_case),
        "validation_execution_errors": sum(r["semantic"]["execution_status"] == "ERROR" for r in records),
        "validation_provider_unavailable": sum(r["semantic"]["execution_status"] == "PROVIDER_UNAVAILABLE" for r in records),
        "semantic_validation_not_run": sum(r["semantic"]["execution_status"] == "NOT_RUN" for r in records),
        "human_confirmed_discrepancies": sum(
            key in discrepancy_ids and decision["decision"] == "Confirmed" for key, decision in resolutions.items()
        ),
        "human_confirmed_validator_findings": human["Confirmed"],
        "human_rejected_validator_findings": human["Rejected"],
        "preliminary_risk_incidents": sum(r["structural"]["incident_count"] for r in records),
        "preliminary_responses_with_risk": sum(r["structural"]["incident_count"] > 0 for r in records),
        "preliminary_candidate_incidents": sum(r["structural"]["candidate_incident_count"] for r in records),
        "preliminary_responses_with_candidate_incidents": sum(r["structural"]["candidate_incident_count"] > 0 for r in records),
    }
