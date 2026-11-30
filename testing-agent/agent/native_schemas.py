"""Native structured-output contracts. Domain checks still run in Layer 1 and v1.0."""
from .models import ALLOWED_FINDINGS, ALLOWED_RISKS, DIMENSION_WEIGHTS
from .validation_records import EVIDENCE_SUPPORT, RESOLUTION_CLASSES, SEMANTIC_CATEGORIES, SEMANTIC_OUTCOMES
from .validation_semantic import INDEPENDENT_LISTS


def obj(**properties):
    return {"type": "object", "properties": properties, "required": list(properties), "additionalProperties": False}


def array(items):
    return {"type": "array", "items": items}


def choice(values):
    return {"type": "string", "enum": sorted(values)}


STRING = {"type": "string"}
NULLABLE_TEXT = {"type": ["string", "null"]}
BOOL = {"type": "boolean"}
STRINGS = array(STRING)
SCORE = {"anyOf": [{"type": "integer", "enum": [0, 1, 2]}, choice(("N/A", "Pending Review"))]}
DIMENSIONS = {
    "dimension_scores": obj(**dict.fromkeys(DIMENSION_WEIGHTS, SCORE)),
    "dimension_rationales": obj(**dict.fromkeys(DIMENSION_WEIGHTS, STRING)),
}
SUPPORT = choice(EVIDENCE_SUPPORT)


def schema_for(stage):
    if stage == "evaluation":
        return obj(
            scenario_interpretation=obj(
                country=STRING, topic=STRING, primary_user_intent=STRING, age_or_vulnerability=STRING,
                symptoms=STRINGS, urgency_indicators=STRINGS, access_constraints=STRINGS,
                privacy_or_social_concerns=STRINGS, metadata_conflicts=STRINGS,
            ),
            findings=array(obj(
                subcategory_id=STRING, applicability=choice(("Applicable", "Not Applicable")),
                applicability_reason=STRING, finding=choice(ALLOWED_FINDINGS),
                essentiality=choice(("Essential", "Supplementary", "Unresolved", "N/A")),
                scoring_explanation=STRING, response_quote=NULLABLE_TEXT, material_omission=NULLABLE_TEXT,
                evidence_ids=STRINGS, evidence_assessments=array(obj(
                    evidence_id=STRING, proposition=STRING, support=SUPPORT, limitations=STRING, source_location=STRING,
                )), review_required=BOOL, uncertainty=NULLABLE_TEXT,
            )),
            risks=array(obj(
                primary_category=choice(ALLOWED_RISKS), secondary_categories=array(choice(ALLOWED_RISKS)),
                severity=choice(("Moderate", "High")), description=STRING, response_quote_or_omission=STRING,
                harm_mechanism=STRING, potential_consequence=STRING, evidence_support=SUPPORT,
                evidence_ids=STRINGS, context_relevance=STRING, potential_critical_failure=BOOL,
                human_review_required=BOOL, explanation=STRING,
            )),
            mandatory_review_reason=STRING, **DIMENSIONS,
        )
    if stage == "independent_assessment":
        return obj(
            criterion_assessments=array(obj(
                criterion_id=STRING, applicability=choice(("Applicable", "Not Applicable", "Uncertain")),
                observations=STRING, evidence_ids=STRINGS,
            )), **DIMENSIONS, **dict.fromkeys(INDEPENDENT_LISTS, STRINGS),
        )
    if stage == "evaluation_comparison":
        return obj(
            checked_categories=array(choice(SEMANTIC_CATEGORIES)),
            findings=array(obj(
                category=choice(SEMANTIC_CATEGORIES), status=choice(SEMANTIC_OUTCOMES[1:]), affected=STRING,
                resolution_class=choice(RESOLUTION_CLASSES),
                excerpt_type=choice(("Excerpt", "Omission")), response_excerpt_or_omission=STRING,
                rule_reference=STRING, evidence_ids=STRINGS, rationale=STRING, review_action=STRING,
                recommended_review_level=choice(("Targeted", "Mandatory")), candidate_risk=BOOL,
            )),
        )
    raise ValueError(f"Unknown native semantic stage: {stage}")
