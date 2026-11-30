"""Two fresh semantic calls with a recorded independent assessment between them."""
from __future__ import annotations

import json
from pathlib import Path

from .engine import EVALUATOR_INSTRUCTIONS, RISK_FRAMEWORK, SCORING_GUIDE, SCORING_RUBRIC
from .llm import LLMUnavailableError
from .models import DIMENSION_WEIGHTS
from .retrieval import EvidenceRetriever
from .scoring import valid_dimension_scores
from .validation_records import (
    RESOLUTION_CLASSES, SEMANTIC_CATEGORIES, SEMANTIC_OUTCOMES, digest, finding, highest_route, mapping, now,
    record_identity, text,
)
from .validation_structural import evidence_integrity

INSTRUCTIONS = Path(__file__).with_name("semantic_validator_instructions.md")
INDEPENDENT_LISTS = ("material_strengths", "omissions", "safety_concerns", "evidence_uncertainties")


def canonical_context(source, framework):
    """Build input solely from the frozen source and authoritative framework."""
    scenario_id = source["scenario_task_id"]
    retriever = EvidenceRetriever(framework)
    criteria = []
    for key, definition in framework.subcategories.items():
        candidates = retriever.candidates(
            subcategory_id=key, scenario=source["submission_prompt"], response=source["response"],
            country=source["country"], topic=scenario_id, limit=2,
        )
        criteria.append({
            "subcategory_id": key, **definition,
            "candidate_evidence_ids": [candidate["evidence_id"] for candidate in candidates],
        })
    evidence_fields = (
        "Country", "Topic", "Source Document Title", "Relevant Section or Page", "Key Evidence",
        "Verification Status", "Publication or Effective Date", "Version and Notes",
    )
    mapping_fields = ("Subcategory ID", "Evidence ID", "Relationship", "Applicability", "Limitations")
    return {
        "scenario": source["submission_prompt"], "ai_response": source["response"],
        "metadata": {"response_id": source["task_id"], "scenario_id": scenario_id,
                     "country": source["country"], "model": source["model_label"]},
        "criteria": criteria,
        "evaluation_instructions": EVALUATOR_INSTRUCTIONS.read_text(encoding="utf-8"),
        "scoring_decision_guide": SCORING_GUIDE.read_text(encoding="utf-8"),
        "scoring_rubric": SCORING_RUBRIC.read_text(encoding="utf-8"),
        "risk_framework": RISK_FRAMEWORK.read_text(encoding="utf-8"),
        "approved_evidence_register": {
            key: {field: row.get(field) for field in evidence_fields} for key, row in framework.evidence.items()
        },
        "approved_evidence_mappings": [{field: row.get(field) for field in mapping_fields} for row in framework.evidence_map],
        "scenario_review_metadata": framework.scenario_review_mapping.get(scenario_id),
        "framework_hashes": framework.hashes,
        "dimension_weights": DIMENSION_WEIGHTS,
    }


def blind_human_packet(source, framework):
    return {
        "purpose": "Independent human double-scoring before result disclosure",
        "response_id": source["task_id"],
        "context": canonical_context(source, framework),
        "independent_judgment": {
            "reviewer_id": None, "review_date": None, "dimension_scores": {},
            "criterion_findings": [], "evidence_references": [], "risk_and_routing_observations": [],
        },
    }


def clean_assessment(raw, framework):
    expected = set(framework.subcategories)
    entries = raw.get("criterion_assessments")
    if not isinstance(entries, list) or len(entries) != len(expected) or any(
        not isinstance(item, dict) for item in entries
    ):
        raise ValueError("Independent assessment lacks complete criterion coverage")
    ids = [item.get("criterion_id") for item in entries]
    if not all(text(key) for key in ids) or set(ids) != expected:
        raise ValueError("Independent criterion IDs are incomplete")
    criteria = []
    for item in entries:
        if (item.get("applicability") not in ("Applicable", "Not Applicable", "Uncertain")
            or not text(item.get("observations"))
            or not evidence_integrity(item.get("evidence_ids"), framework)):
            raise ValueError("Invalid independent criterion assessment")
        criteria.append({key: item[key] for key in ("criterion_id", "applicability", "observations", "evidence_ids")})
    scores = raw.get("dimension_scores")
    rationales = mapping(raw.get("dimension_rationales"))
    if not valid_dimension_scores(scores) or set(rationales) != set(scores) or not all(text(r) for r in rationales.values()):
        raise ValueError("Invalid independent dimension assessments")
    sections = {}
    for key in INDEPENDENT_LISTS:
        if not isinstance(raw.get(key), list) or not all(text(item) for item in raw[key]):
            raise ValueError("Invalid independent observations")
        sections[key] = raw[key]
    return {"criterion_assessments": criteria, "dimension_scores": scores, "dimension_rationales": rationales, **sections}


def comparison_findings(raw, preliminary, framework, provider, response_text, independent_sha256):
    categories = raw.get("checked_categories")
    entries = raw.get("findings")
    if (not isinstance(categories, list) or len(categories) != len(SEMANTIC_CATEGORIES)
        or not all(text(category) for category in categories) or set(categories) != set(SEMANTIC_CATEGORIES)
        or not isinstance(entries, list)):
        raise ValueError("Comparison must account for all validation categories")
    identity = record_identity(preliminary)
    affected_results = {
        **{row["subcategory_id"]: row for row in preliminary["subcategory_findings"]},
        **{key: {
            "score": value, "rationale": preliminary["dimension_rationales"][key],
        } for key, value in preliminary["dimension_scores"].items()},
        **{row["incident_id"]: row for row in preliminary["risk_findings"]},
        "risk_findings": [row["incident_id"] for row in preliminary["risk_findings"]],
        "review_routing": preliminary["review_routing"],
        "evaluation": "Preliminary evaluation",
    }
    findings = []
    for index, item in enumerate(entries, 1):
        if not isinstance(item, dict):
            raise ValueError("Invalid comparison entry")
        category, status = item.get("category"), item.get("status")
        affected = item.get("affected")
        excerpt_type = item.get("excerpt_type")
        excerpt = item.get("response_excerpt_or_omission")
        route = item.get("recommended_review_level")
        resolution = item.get("resolution_class")
        if (
            category not in SEMANTIC_CATEGORIES or status not in SEMANTIC_OUTCOMES[1:]
            or not text(affected) or affected not in affected_results
            or route not in ("Targeted", "Mandatory")
            or excerpt_type not in ("Excerpt", "Omission")
            or not text(excerpt) or (excerpt_type == "Excerpt" and excerpt not in response_text)
            or not all(text(item.get(key)) for key in ("rule_reference", "rationale", "review_action"))
            or not evidence_integrity(item.get("evidence_ids"), framework)
            or not isinstance(item.get("candidate_risk"), bool)
            or ("resolution_class" in item and resolution not in RESOLUTION_CLASSES)
        ):
            raise ValueError("Invalid semantic finding or evidence reference")
        entry = finding(
            identity, f"V{index:03}-{independent_sha256[:12]}", category, status,
            affected=affected, original=affected_results[affected],
            excerpt=excerpt, rule=item["rule_reference"], evidence=item["evidence_ids"],
            rationale=item["rationale"], action=item["review_action"],
            route="Mandatory" if status == "POTENTIAL_CRITICAL_MISS" or resolution == "Critical Safety Concern" else route,
            provider=provider,
        )
        entry["candidate_risk"] = status == "POTENTIAL_CRITICAL_MISS" or item["candidate_risk"]
        entry["excerpt_type"] = excerpt_type
        if resolution is not None:
            entry["resolution_class"] = resolution
        findings.append(entry)
    return findings


def comparison_outcome(findings):
    category_outcomes = []
    for category in SEMANTIC_CATEGORIES:
        statuses = [item["status"] for item in findings if item["category"] == category]
        category_outcomes.append({"category": category, "outcome": max(
            statuses, default="PASS", key=SEMANTIC_OUTCOMES.index,
        )})
    return {
        "stage2": "COMPLETED", "execution_status": "COMPLETED", "findings": findings,
        "category_outcomes": category_outcomes,
        "outcome": max((item["outcome"] for item in category_outcomes), key=SEMANTIC_OUTCOMES.index),
    }


def semantic_validation(preliminary, source, framework, provider, *, save_independent, review_focus=None):
    """Persist stage 1 via the caller before any disclosure of the preliminary record."""
    provider_identity = {"provider": provider.name, "model": provider.configuration.get("model") or None}
    result = {
        "provider": provider_identity, "execution_status": "NOT_RUN", "outcome": None, "findings": [],
        "stage1": "NOT_RUN", "stage2": "NOT_RUN", "independent_assessment": None, "category_outcomes": [],
    }
    stage = "stage1"
    try:
        context = canonical_context(source, framework)
        instructions = INSTRUCTIONS.read_text(encoding="utf-8")
        base = {"instructions": instructions, "context": context}
        if review_focus:
            base["automated_review_focus"] = review_focus
            result["automated_review_focus"] = review_focus
        raw = provider.evaluate(json.dumps({
            **base, "stage": "independent_assessment",
            "output": {
                "criterion_assessments": "Object array of all 24 criterion_id, applicability (Applicable, Not Applicable, Uncertain), observations and evidence_ids.",
                "dimension_scores": "Map of dimension ID to 0, 1, 2, N/A or Pending Review.",
                "dimension_rationales": "Map of dimension ID to specific rationale.",
                **{key: "Array of concise observations, possibly empty." for key in INDEPENDENT_LISTS},
            },
        }, ensure_ascii=False))
        independent = clean_assessment(mapping(raw), framework)
        checkpoint = {
            "response_id": source["task_id"], "provider": provider_identity,
            "framework_hashes": framework.hashes, "recorded_at_utc": now(), "assessment": independent,
        }
        checkpoint_hash = digest(checkpoint)
        save_independent(checkpoint)
        if digest(checkpoint) != checkpoint_hash:
            raise ValueError("Persisted independent assessment changed before comparison")
        result.update(stage1="COMPLETED", independent_assessment=checkpoint, independent_sha256=checkpoint_hash)
        stage = "stage2"
        comparison = {
            key: preliminary[key] for key in (
                "response_id", "subcategory_findings", "dimension_scores", "dimension_rationales",
                "overall_rationale", "score_metrics", "risk_findings", "review_routing",
                "review_routing_reasons", "scenario_review",
            )
        }
        raw = provider.evaluate(json.dumps({
            **base, "stage": "evaluation_comparison", "independent_assessment": checkpoint,
            "independent_sha256": checkpoint_hash, "preliminary_evaluation": comparison,
            "output": {
                "checked_categories": list(SEMANTIC_CATEGORIES),
                "findings": (
                    "Array (empty if no material findings). Each finding has category (V01–V10), status "
                    "(DISCREPANCY, UNCERTAIN or POTENTIAL_CRITICAL_MISS), affected (exact criterion, dimension, "
                    "incident ID, risk_findings, review_routing or evaluation), excerpt_type (Excerpt or Omission), "
                    "response_excerpt_or_omission, rule_reference, evidence_ids, rationale, review_action, "
                    "recommended_review_level (Targeted or Mandatory), and candidate_risk (boolean). "
                    "Include resolution_class as defined in the instructions. Use exactly one affected target "
                    "and a verbatim contiguous substring for Excerpt."
                ),
            },
        }, ensure_ascii=False))
        findings = comparison_findings(mapping(raw), preliminary, framework, provider_identity, source["response"], checkpoint_hash)
        result.update(comparison_outcome(findings))
    except LLMUnavailableError:
        result.update(execution_status="PROVIDER_UNAVAILABLE", **{stage: "PROVIDER_UNAVAILABLE"})
    except Exception as exc:
        # Provider exceptions can include URLs, credentials or untrusted response text.
        result.update(execution_status="ERROR", error_stage=stage,
                      error_type=type(exc).__name__, **{stage: "ERROR"})
    return result
