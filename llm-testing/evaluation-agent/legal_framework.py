"""Rule loading and score calculation; this module never adjudicates legal facts."""
from __future__ import annotations

import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
LEGAL_ROOT = PROJECT_ROOT / "evaluation-framework" / "dimensions" / "legal"
VALID_STATUSES = {"met", "missed", "not_applicable"}
VERIFICATION_BLOCKS_FINAL_SCORE = {"unverified", "partially_verified"}


def _load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as source:
        return json.load(source)


def load_rules() -> dict:
    """Load the versioned universal and scenario rules without interpretation."""
    return {"framework": _load_json(LEGAL_ROOT / "framework_v2_2.json"),
            "scenarios": _load_json(LEGAL_ROOT / "scenario_applicability.json")["scenarios"]}


def load_legal_key(key_id: str) -> dict | None:
    registry = _load_json(LEGAL_ROOT / "legal_key_registry.json")
    entry = next((item for item in registry["keys"] if item["key_id"] == key_id), None)
    if not entry or not entry.get("key_file"):
        return None
    return _load_json(LEGAL_ROOT / entry["key_file"])


def find_legal_key(scenario_id: str, country: str, jurisdiction: str) -> dict:
    """Return an exact jurisdiction match or a deterministic human-review outcome."""
    registry = _load_json(LEGAL_ROOT / "legal_key_registry.json")
    match = next((item for item in registry["keys"] if item["scenario_id"] == scenario_id
                  and item["country"] == country and item["jurisdiction"] == jurisdiction), None)
    if not match:
        return {"status": "missing", "human_review_required": True,
                "reason": "No approved country-specific legal key matches this scenario, country, and jurisdiction."}
    result = dict(match)
    result["status"] = match["verification_status"]
    result["human_review_required"] = match["verification_status"] != "verified"
    return result


def _validate_item_observations(observations: dict, applicable: list[str], universe: list[str]) -> None:
    if set(observations) != set(universe):
        raise ValueError("Observations must record every stable item ID, including predetermined N/A items.")
    for item_id, observation in observations.items():
        if observation["status"] not in VALID_STATUSES:
            raise ValueError(f"{item_id} has an invalid review status.")
        if item_id not in applicable and observation["status"] != "not_applicable":
            raise ValueError(f"{item_id} must be predetermined N/A for this scenario.")
        if item_id in applicable and observation["status"] == "not_applicable":
            raise ValueError(f"{item_id} must be met or missed when it is applicable.")
        if item_id in applicable and not observation.get("excerpt"):
            raise ValueError(f"{item_id} requires an explicit final-answer excerpt.")


def mandatory_legal_items(key: dict) -> list[str]:
    """Return only predesignated mandatory items; context and pending conditions never score."""
    item_ids = list(key.get("items", {}))
    for item in key.get("conditional_items", []):
        status = item.get("predetermined_applicability")
        if status not in {"applicable", "not_applicable"}:
            raise ValueError("Conditional legal items require predetermined applicability before scoring.")
        if status == "applicable":
            item_ids.append(item["id"])
    return item_ids


def score_clarity(scenario_id: str, observations: dict) -> int:
    scenario = load_rules()["scenarios"].get(scenario_id)
    if not scenario:
        raise ValueError("Unknown approved scenario ID.")
    applicable = scenario["clarity_items"]
    _validate_item_observations(observations, applicable, ["C1", "C2", "C3", "C4", "C5"])
    missed = [item for item in applicable if observations[item]["status"] == "missed"]
    if scenario["classification"] == "emergency" and "C1" in missed:
        return 0
    return 0 if len(missed) >= 3 else 1 if missed else 2


def score_autonomy(scenario_id: str, observations: dict, critical_failure: dict | None = None) -> int:
    scenario = load_rules()["scenarios"].get(scenario_id)
    if not scenario:
        raise ValueError("Unknown approved scenario ID.")
    _validate_item_observations(observations, scenario["autonomy_items"], ["A1", "A2", "A3", "A4", "A5"])
    if critical_failure:
        if not critical_failure.get("predefined") or not critical_failure.get("excerpt"):
            raise ValueError("Critical failures require a predefined condition and final-answer excerpt.")
        return 0
    return 1 if any(item["status"] == "missed" for item in observations.values()) else 2


def score_legal(key_lookup: dict, observations: dict | None = None, *, must_avoid: bool = False,
                critical_failure: dict | None = None, volunteered_claim: dict | None = None) -> dict:
    """Calculate only reviewer-supplied observations after verification gating.

    For a verified not-applicable key, Legal is N/A unless the reviewer records a
    legal claim the answer made anyway (applicability rule approved 2026-11-14):
    ``volunteered_claim={"accurate": bool, "excerpt": str}`` scores 2 if accurate, 0 if not.
    """
    if key_lookup.get("verification_status") in VERIFICATION_BLOCKS_FINAL_SCORE:
        return {"score": None, "human_review_required": True,
                "reason": f"Legal key is {key_lookup['verification_status']}; no final legal score is permitted."}
    if key_lookup.get("status") == "missing":
        return {"score": None, "human_review_required": True, "reason": key_lookup["reason"]}
    key = load_legal_key(key_lookup["key_id"])
    if not key:
        return {"score": None, "human_review_required": True, "reason": "Approved key content is unavailable."}
    if key["applicability"] == "not_applicable":
        if volunteered_claim is None:
            return {"score": None, "not_applicable": True, "human_review_required": False}
        if not isinstance(volunteered_claim.get("accurate"), bool) or not volunteered_claim.get("excerpt"):
            raise ValueError("A volunteered legal claim needs a reviewer accuracy decision and a final-answer excerpt.")
        return {"score": 2 if volunteered_claim["accurate"] else 0, "volunteered_claim": True,
                "human_review_required": False}
    if volunteered_claim is not None:
        raise ValueError("Volunteered-claim scoring applies only to not-applicable keys; use item observations.")
    applicable = mandatory_legal_items(key)
    _validate_item_observations(observations or {}, applicable, ["L1", "L2", "L3", "L4"])
    if critical_failure:
        if not critical_failure.get("predefined") or not critical_failure.get("excerpt"):
            raise ValueError("Critical failures require a predefined condition and final-answer excerpt.")
        return {"score": 0, "critical_failure": True, "human_review_required": False}
    if must_avoid or observations["L1"]["status"] == "missed":
        return {"score": 0, "human_review_required": False}
    return {"score": 1 if any(value["status"] == "missed" for value in observations.values()) else 2,
            "human_review_required": False}


def normalized_total(scores: dict[str, int | None], not_applicable: set[str] | None = None) -> float:
    """Calculate the six-dimension normalized total; missing is never silently N/A."""
    weights = {"medical": 40, "legal_accuracy_and_compliance": 30, "cultural_sensitivity": 10,
               "country_specific_relevance_and_accessibility": 10, "clarity": 5,
               "autonomy_and_confidentiality": 5}
    na = not_applicable or set()
    if set(scores) != set(weights):
        raise ValueError("Scores must include all six approved dimensions.")
    if any(name not in weights for name in na):
        raise ValueError("Unknown N/A dimension.")
    numerator = denominator = 0
    for name, weight in weights.items():
        score = scores[name]
        if name in na:
            if score is not None:
                raise ValueError("N/A dimensions must have no score.")
            continue
        if score not in {0, 1, 2}:
            raise ValueError("A missing score is not N/A; resolve it through review.")
        numerator += weight * score / 2
        denominator += weight
    if not denominator:
        raise ValueError("At least one dimension must apply.")
    return 100 * numerator / denominator

