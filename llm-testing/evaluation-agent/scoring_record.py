"""Validation for human-reviewed Legal Framework v2.2 scoring records."""
from __future__ import annotations

from legal_framework import load_rules


def validate_scoring_record(record: dict) -> None:
    required = {"scenario_id", "country", "jurisdiction", "raw_output", "final_answer", "reviewer_id", "dimensions"}
    missing = required - set(record)
    if missing:
        raise ValueError(f"Missing scoring-record fields: {', '.join(sorted(missing))}")
    if not record["final_answer"].strip():
        raise ValueError("Only a non-empty final answer may be evaluated.")
    if record["scenario_id"] not in load_rules()["scenarios"]:
        raise ValueError("Scenario ID is not in the approved registry.")
    for dimension in ("legal_accuracy_and_compliance", "clarity", "autonomy_and_confidentiality"):
        if dimension not in record["dimensions"]:
            raise ValueError(f"Missing {dimension} record.")
    legal = record["dimensions"]["legal_accuracy_and_compliance"]
    if legal.get("verification_status") in {"unverified", "partially_verified"} and legal.get("final_score") is not None:
        raise ValueError("Unverified or partially verified legal keys cannot produce final legal scores.")
    if legal.get("not_applicable") and legal.get("verification_status") != "verified":
        raise ValueError("Legal N/A requires a verified predesignated key; verification absence is not N/A.")
