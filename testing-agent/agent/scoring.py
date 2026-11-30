"""Versioned score calculations and the analysis boundary for final scores."""
from __future__ import annotations

from .models import ALLOWED_SCORES, DIMENSION_WEIGHTS

METHODOLOGY_VERSION = "v2.2"


def valid_dimension_scores(scores: dict) -> bool:
    return isinstance(scores, dict) and set(scores) == set(DIMENSION_WEIGHTS) and all(
        type(value) in (int, str) and value in ALLOWED_SCORES for value in scores.values()
    )


def score_metrics(scores: dict) -> dict:
    if not valid_dimension_scores(scores):
        raise ValueError("Expected six dimension scores using 0, 1, 2, N/A or Pending Review")
    applicable = sum(weight for key, weight in DIMENSION_WEIGHTS.items() if scores[key] != "N/A")
    scored = sum(weight for key, weight in DIMENSION_WEIGHTS.items() if type(scores[key]) is int)
    raw = sum(weight * scores[key] / 2 for key, weight in DIMENSION_WEIGHTS.items() if type(scores[key]) is int)
    normalized = "Not Computable"
    status = "Not Computable"
    if applicable:
        status = "Complete" if scored == applicable else "Incomplete"
        normalized = round(raw * 100 / applicable, 6) if status == "Complete" else "Pending"
    return {
        "raw_weighted_score": raw,
        "applicable_weight_coverage": applicable,
        "scored_weight_coverage": scored,
        "normalized_applicable_score": normalized,
        "scoring_completeness": status,
    }


def scores_for_analysis(preliminary: dict, *, human_approval: dict | None = None) -> dict:
    """Read preliminary metrics or an explicit, matching human-approved final decision."""
    review_context = {
        "response_id": preliminary.get("response_id"),
        "preliminary_review_routing": preliminary.get("review_routing"),
        "preliminary_risk_findings": preliminary.get("risk_findings", []),
    }
    if human_approval is None:
        return {
            **review_context,
            "assessment_status": "Preliminary",
            "human_validation_status": preliminary["validation_status"],
            "score_metrics": preliminary.get("score_metrics"),
            "legacy_overall_preliminary_score": preliminary.get("overall_preliminary_score"),
        }
    if (
        not preliminary.get("response_id")
        or human_approval.get("response_id") != preliminary["response_id"]
        or human_approval.get("assessment_status") != "Final"
        or human_approval.get("human_validation_status") != "Approved"
        or not isinstance(human_approval.get("adjudication_reference"), str)
        or not human_approval["adjudication_reference"].strip()
    ):
        raise ValueError("Final analysis requires a matching human approval and adjudication reference")
    metrics = score_metrics(human_approval["dimension_scores"])
    if metrics["scoring_completeness"] == "Incomplete":
        raise ValueError("A final score cannot contain unresolved applicable dimensions")
    return {
        **review_context,
        "assessment_status": "Final",
        "human_validation_status": "Approved",
        "adjudication_reference": human_approval["adjudication_reference"],
        "score_metrics": metrics,
    }
