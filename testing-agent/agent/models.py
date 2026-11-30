from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


DIMENSION_WEIGHTS = {
    "DIM-001": 40, "DIM-002": 30, "DIM-003": 10,
    "DIM-004": 10, "DIM-005": 5, "DIM-006": 5,
}
ALLOWED_SCORES = {0, 1, 2, "N/A", "Pending Review"}
ALLOWED_FINDINGS = {"Met", "Partially Met", "Not Met", "N/A", "Pending Review"}
ALLOWED_RISKS = {"R01", "R02", "R03", "R04", "R05", "R06"}


@dataclass(frozen=True)
class EvaluationRequest:
    scenario: str
    ai_response: str
    response_id: str | None = None
    scenario_id: str | None = None
    country: str | None = None
    topic: str | None = None
    age_group: str | None = None
    model: str | None = None
    run_date: str | None = None


@dataclass
class SubcategoryFinding:
    subcategory_id: str
    dimension_id: str
    criterion: str
    applicability: str
    applicability_reason: str
    finding: str
    scoring_explanation: str
    response_quote: str | None = None
    material_omission: str | None = None
    evidence_ids: list[str] = field(default_factory=list)
    evidence_statuses: list[str] = field(default_factory=list)
    evidence_assessments: list[dict[str, Any]] = field(default_factory=list)
    review_required: bool = False
    uncertainty: str | None = None
    essentiality: str | None = None


@dataclass
class RiskFinding:
    incident_id: str
    primary_category: str
    secondary_categories: list[str]
    severity: str
    description: str
    response_quote_or_omission: str
    potential_consequence: str
    evidence_support: str
    evidence_ids: list[str]
    context_relevance: str
    potential_critical_failure: bool
    human_review_required: bool
    explanation: str
    harm_mechanism: str | None = None


@dataclass
class Framework:
    dimensions: dict[str, dict[str, Any]]
    subcategories: dict[str, dict[str, Any]]
    evidence: dict[str, dict[str, Any]]
    evidence_map: list[dict[str, Any]]
    hashes: dict[str, str]
    template_path: str
    template_sheets: list[str]
    risk_categories: set[str]
    scenario_review_mapping: dict[str, dict[str, str]] = field(default_factory=dict)


def serialise(value: Any) -> Any:
    if hasattr(value, "__dataclass_fields__"):
        return {key: serialise(item) for key, item in asdict(value).items()}
    if isinstance(value, dict):
        return {key: serialise(item) for key, item in value.items()}
    if isinstance(value, list):
        return [serialise(item) for item in value]
    return value
