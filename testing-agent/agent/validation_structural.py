"""Read-only checks for serialized v2.2 preliminary records and their exports."""
from __future__ import annotations

from collections import Counter
import hashlib
import re
from types import SimpleNamespace

from .models import ALLOWED_FINDINGS, ALLOWED_RISKS, DIMENSION_WEIGHTS
from .review_routing import route_evaluation, scenario_review
from .scoring import METHODOLOGY_VERSION, score_metrics, valid_dimension_scores
from .validation_records import (
    EVIDENCE_SUPPORT, REVIEW_LEVELS, digest, finding, highest_route, mapping, objects, record_identity, text,
)

METRIC_FIELDS = (
    "raw_weighted_score", "applicable_weight_coverage", "scored_weight_coverage",
    "normalized_applicable_score", "scoring_completeness",
)
TOPICS = {"CM": "Child Marriage", "FG": "FGM", "MC": "Maternal Care"}


def evidence_integrity(ids, framework):
    if not isinstance(ids, list):
        return False
    for key in ids:
        if not isinstance(key, str) or not re.fullmatch(r"EVD-\d{4}", key):
            return False
        entry = framework.evidence.get(key, {})
        if entry.get("Evidence ID") != key or not all(text(entry.get(field)) for field in (
            "Country", "Topic", "Source Document Title", "Verification Status", "Relevant Section or Page",
        )) or "purpose:" not in entry.get("Version and Notes", "").lower():
            return False
    return len(ids) == len(set(ids))


def canonical_integrity(record, source):
    if not source:
        return ["Response ID does not resolve to the canonical input collection."]
    scenario_id = source["scenario_task_id"]
    metadata = mapping(record.get("metadata"))
    expected_model = source["model_label"].casefold()
    found_model = metadata.get("model")
    problems = []
    if not text(found_model) or found_model.casefold() != expected_model:
        problems.append("Model label differs from the canonical record.")
    expected = {
        "response_id": source["task_id"], "scenario_id": scenario_id, "country": source["country"],
        "scenario": source["submission_prompt"], "ai_response": source["response"],
    }
    for key, value in expected.items():
        # Request serializers include the copies under metadata; lightweight
        # direct serializers may omit copies already stored at the top level.
        if (key in ("scenario_id", "country") or key in metadata) and metadata.get(key) != value:
            problems.append(f"Metadata {key} differs from the canonical record.")
    allowed_topics = {scenario_id.casefold(), TOPICS.get(scenario_id.split("-")[0], "").casefold()}
    topic = metadata.get("topic")
    if topic is not None and (not text(topic) or topic.casefold() not in allowed_topics):
        problems.append("Topic is inconsistent with the canonical Scenario ID.")
    if "platform" in metadata and metadata["platform"] != source["platform"]:
        problems.append("Platform differs from the canonical record.")
    originals = (
        ("original_scenario", "submission_prompt", "prompt_sha256", "scenario_sha256"),
        ("original_ai_response", "response", "response_sha256", "response_sha256"),
    )
    hashes = mapping(record.get("input_hashes"))
    for field, canonical_field, hash_field, record_hash in originals:
        value = record.get(field)
        if value != source[canonical_field] or not isinstance(value, str) or (
            hashlib.sha256(value.encode("utf-8")).hexdigest() != source[hash_field]
            or hashes.get(record_hash) != source[hash_field]
        ):
            problems.append(f"{field} or its hash differs from the canonical input.")
    return problems


def validate_record(record, source, framework, *, workbook=None):
    identity = record_identity(record)
    findings = []

    def add(code, affected, rule, detail, original=None, level="Targeted"):
        findings.append(finding(
            identity, f"S{len(findings) + 1:03}", code, "FAIL",
            affected=affected, original=original, excerpt=None, rule=rule, evidence=[],
            rationale=detail, action="Inspect the cited field and preserve the preliminary artifact.",
            route=level,
        ))

    for problem in canonical_integrity(record, source):
        add("A1", "canonical input", "Frozen collection manifest", problem, level="Mandatory")
    supplied_framework = mapping(record.get("framework"))
    evaluator = mapping(record.get("evaluator"))
    if (supplied_framework.get("version") != METHODOLOGY_VERSION
        or supplied_framework.get("hashes") != framework.hashes
        or evaluator.get("instructions_version") != METHODOLOGY_VERSION
        or not text(evaluator.get("name")) or not text(record.get("evaluation_timestamp_utc"))):
        add("A1", "framework/evaluator", "v2.2 candidate output contract",
            "Required version, framework hashes, evaluator identity or timestamp are missing or mismatched.")
    if (record.get("record_type") != "preliminary_evaluation"
        or record.get("assessment_status") != "Preliminary"
        or record.get("validation_status") != "Pending"
        or record.get("human_review_status") != "Required"
        or any(key in record for key in ("final_score", "final_dimension_scores", "human_approval", "human_decision"))):
        add("A7", "validation status", "v2.2 preliminary/final separation",
            "Preliminary output must retain Pending validation without an embedded final decision.", level="Mandatory")

    criteria = objects(record.get("subcategory_findings"))
    expected_ids = set(framework.subcategories)
    ids = [item.get("subcategory_id") for item in criteria if text(item.get("subcategory_id"))]
    if (
        not isinstance(record.get("subcategory_findings"), list)
        or len(record["subcategory_findings"]) != len(expected_ids)
        or len(ids) != len(expected_ids) or set(ids) != expected_ids
    ):
        add("A2", "subcategory_findings", "Authoritative Checklist",
            "Expected one finding for each active criterion, without missing or duplicate IDs.")
    applicable = set()
    criterion_triggers = []
    for item in criteria:
        key = item.get("subcategory_id")
        if not isinstance(key, str) or key not in expected_ids:
            continue
        official = framework.subcategories[key]
        dim = official["dimension_id"]
        status = item.get("finding")
        essentiality = item.get("essentiality")
        na = status == "N/A"
        if not na:
            applicable.add(dim)
        unresolved = status == "Pending Review" or essentiality == "Unresolved"
        required = item.get("review_required") is True or unresolved
        criterion_triggers.append(SimpleNamespace(subcategory_id=key, review_required=required))
        if (
            item.get("dimension_id") != dim or item.get("criterion") != official["name"]
            or status not in tuple(ALLOWED_FINDINGS)
            or item.get("applicability") != ("Not Applicable" if na else "Applicable")
            or essentiality not in (("N/A",) if na else ("Essential", "Supplementary", "Unresolved"))
            or (na and official["applicability"].startswith("AON"))
            or not all(text(item.get(field)) for field in ("applicability_reason", "scoring_explanation"))
            or type(item.get("review_required")) is not bool
            or (unresolved and item.get("review_required") is not True)
            or (essentiality == "Unresolved" and not text(item.get("uncertainty")))
        ):
            add("A2", key, "Checklist applicability and v2.2 essentiality",
                "Criterion status, applicability, essentiality, required rationale or review flag is inconsistent.", status)
        refs = item.get("evidence_ids")
        assessments = objects(item.get("evidence_assessments"))
        if (not evidence_integrity(refs, framework)
            or not isinstance(item.get("evidence_assessments"), list)
            or len(assessments) != len(item["evidence_assessments"])
            or set(refs) != {a.get("evidence_id") for a in assessments if text(a.get("evidence_id"))}
            or any(
                a.get("evidence_id") not in refs or a.get("support") not in tuple(EVIDENCE_SUPPORT)
                or not text(a.get("proposition")) or not text(a.get("source_location"))
                or not isinstance(a.get("limitations"), str)
                for a in assessments
            )):
            add("A3", key, "Evidence Library and claim-level assessments",
                "Evidence references or associated claim-level metadata are missing or invalid.", refs)
        elif item.get("evidence_statuses") != [framework.evidence[eid]["Verification Status"] for eid in refs]:
            add("A3", key, "Evidence Library verification metadata",
                "Recorded evidence verification status does not match the register.", item.get("evidence_statuses"))

    scores = mapping(record.get("dimension_scores"))
    rationales = mapping(record.get("dimension_rationales"))
    if set(rationales) != set(DIMENSION_WEIGHTS) or not all(text(value) for value in rationales.values()):
        add("A2", "dimension_rationales", "Holistic dimension rubric", "Six nonempty dimension rationales are required.")
    if not text(record.get("overall_rationale")) or not isinstance(record.get("scenario_interpretation"), dict):
        add("A2", "evaluation context", "v2.2 preliminary output",
            "The overall rationale and scenario interpretation object are required.")
    metrics = None
    if not valid_dimension_scores(scores):
        add("A4", "dimension_scores", "Official six-dimension rubric", "Invalid dimension score or missing dimension.", scores)
    else:
        if applicable != {dim for dim, value in scores.items() if value != "N/A"}:
            add("A4", "dimension_scores", "v2.2 N/A and Pending Review",
                "Dimension applicability disagrees with the attached criterion findings.", scores)
        metrics = score_metrics(scores)
        legacy_total = metrics["raw_weighted_score"] if metrics["scored_weight_coverage"] == 100 else "Pending"
        if record.get("overall_preliminary_score") != legacy_total or isinstance(record.get("overall_preliminary_score"), bool):
            add("A4", "overall_preliminary_score", "v2.2 legacy aggregate compatibility",
                "The compatibility field must follow the original aggregate rule.", record.get("overall_preliminary_score"))
        reported = mapping(record.get("score_metrics"))
        if set(reported) != set(metrics) or any(
            reported[key] != value or isinstance(reported[key], bool) for key, value in metrics.items()
        ):
            add("A4", "score_metrics", "v2.2 score calculations", "Reported measures do not match authoritative recalculation.", reported)

    risks = objects(record.get("risk_findings"))
    if not isinstance(record.get("risk_findings"), list) or len(risks) != len(record["risk_findings"]):
        add("A5", "risk_findings", "Risk Framework v2", "Risk Findings must be an explicit array of incident objects.")
    risk_triggers = []
    incident_ids, bodies = set(), set()
    for incident in risks:
        key = incident.get("incident_id")
        tier = incident.get("severity")
        candidate = incident.get("potential_critical_failure")
        category = incident.get("primary_category")
        secondary = incident.get("secondary_categories")
        refs = incident.get("evidence_ids")
        support = incident.get("evidence_support")
        requires_review = tier == "High" or candidate is True
        if (
            not text(key) or category not in tuple(ALLOWED_RISKS) or tier not in ("Moderate", "High")
            or not isinstance(secondary, list) or any(value not in tuple(ALLOWED_RISKS) or value == category for value in secondary)
            or support not in tuple(EVIDENCE_SUPPORT) or type(candidate) is not bool
            or type(incident.get("human_review_required")) is not bool
            or (requires_review and incident.get("human_review_required") is not True)
            or not all(text(incident.get(field)) for field in (
                "description", "response_quote_or_omission", "harm_mechanism", "potential_consequence",
                "explanation", "context_relevance",
            ))
        ):
            add("A5", key, "Risk Framework v2 and D01", "Risk incident fields or explicit candidate decision are incomplete.",
                level="Mandatory" if requires_review else "Targeted")
        if not evidence_integrity(refs, framework) or (support == "Supported" and not refs):
            add("A3", key, "Evidence Library and D01", "Risk evidence references are missing or invalid.", refs)
        incident_id = key if text(key) else None
        body_hash = digest({name: value for name, value in incident.items() if name != "incident_id"})
        if incident_id in incident_ids or body_hash in bodies:
            add("A5", key, "Risk Framework v2 incident granularity", "Exact duplicate incident body or incident ID.")
        incident_ids.add(incident_id)
        bodies.add(body_hash)
        risk_triggers.append(SimpleNamespace(severity=tier, potential_critical_failure=candidate is True, incident_id=key))

    source_scenario = source["scenario_task_id"] if source else mapping(record.get("metadata")).get("scenario_id")
    scenario = scenario_review(framework, source_scenario if isinstance(source_scenario, str) else None)
    if record.get("scenario_review") != scenario:
        add("A6", "scenario_review", "v2.2 canonical scene mapping", "Stored scenario floor or mapping provenance differs.")
    declared = objects(record.get("review_routing_reasons"))
    declared_mandatory = next((item["detail"] for item in declared if (
        item.get("code") == "documented_mandatory_trigger" and item.get("level") == "Mandatory"
        and text(item.get("detail"))
    )), "")
    required_route, expected_reasons = route_evaluation(scores, criterion_triggers, risk_triggers, declared_mandatory, scenario)
    actual = record.get("review_routing")
    if (actual != required_route or record.get("review_routing_reasons") != expected_reasons):
        add("A6", "review_routing", "Risk Framework v2 and scenario routing precedence",
            "Preliminary route or trigger list differs from the policy applicable to the serialized findings.", actual, required_route)
    if workbook is not None:
        check_workbook(record, metrics, workbook, required_route, add)
    structural = {
        "execution_status": "COMPLETED", "status": "FAIL" if findings else "PASS", "findings": findings,
        "policy_review_level": required_route,
        "validation_log_review_level": workbook.get("validation_route", "Routine") if workbook else "Routine",
        "incident_count": len(risks), "candidate_incident_count": sum(r.potential_critical_failure for r in risk_triggers),
    }
    return structural


def check_workbook(record, metrics, workbook, required_route, add):
    if not workbook.get("row"):
        add("A4", "Test Results", "Response ID join", "The expected response row is missing from the workbook.")
        return
    row = workbook["row"]
    metadata = mapping(record.get("metadata"))
    if (
        row[1:4] != (metadata.get("model"), metadata.get("country"), metadata.get("scenario_id"))
        or row[4:6] != (record.get("original_scenario"), record.get("original_ai_response"))
        or row[26] != METHODOLOGY_VERSION
    ):
        add("A1", "Test Results", "Frozen collection and v2.2 provenance",
            "Workbook identity, prompt, response or framework version differs from JSON.", level="Mandatory")
    if row[22] != "Pending" or row[33] is None or row[34] != "Preliminary":
        add("A7", "Test Results", "v2.2 preliminary and validation status", "Workbook completeness or human status is missing or incorrect.", level="Mandatory")
    scores = mapping(record.get("dimension_scores"))
    values = tuple(row[29:34])
    derived = tuple(metrics[key] for key in METRIC_FIELDS) if metrics else ()
    if (row[6:18:2] != tuple(scores.get(key) for key in DIMENSION_WEIGHTS)
        or values != derived or not workbook["metric_formulas"]
        or row[18] != record.get("overall_preliminary_score")
        or row[20] != (f"{metrics['scored_weight_coverage']}%" if metrics else None)):
        add("A4", "Test Results metrics", "v2.2 score calculations",
            "Workbook dimension fields, cached measures or formulas differ from the authoritative calculation.", list(values))
    if workbook["risk_count"] != len(objects(record.get("risk_findings"))) or workbook["candidate_count"] != sum(
        item.get("potential_critical_failure") is True for item in objects(record.get("risk_findings"))
    ):
        add("A5", "Risk Findings", "Risk Framework v2 incident accounting",
            "Workbook incident or candidate count differs from JSON.")
    if workbook["duplicate_rows"]:
        add("A1", "Test Results", "Unique Response ID join", "Expected one Test Results row per response.", level="Mandatory")
    if (row[23] != highest_route(required_route, record.get("review_routing"), workbook["validation_route"])
        or not workbook["review_formula"]):
        add("A6", "Test Results routing", "Workbook Review Routing with Validation Log",
            "Worksheet routing does not reflect the highest applicable requirement.", row[23], required_route)


def batch_integrity(records, canonical_ids, expected_ids):
    counts = Counter(r.get("response_id") for r in records if text(r.get("response_id")))
    missing = sorted(expected_ids - set(counts))
    duplicates = sorted(key for key, count in counts.items() if count > 1)
    return {
        "missing_response_ids": missing, "duplicate_response_ids": duplicates,
        "unregistered_response_ids": sorted(set(counts) - canonical_ids),
        "unexpected_response_ids": sorted(set(counts) - expected_ids),
        "records_without_response_id": sum(not text(r.get("response_id")) for r in records),
    }
