"""Shared identifiers, immutable-source links and routing for validation sidecars."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json

VALIDATOR_VERSION = "v1.0"
REVIEW_LEVELS = {"Routine": 0, "Targeted": 1, "Mandatory": 2}
EVIDENCE_SUPPORT = {"Supported", "Partial/Uncertain", "Unsupported"}
SEMANTIC_OUTCOMES = ("PASS", "UNCERTAIN", "DISCREPANCY", "POTENTIAL_CRITICAL_MISS")
SEMANTIC_CATEGORIES = tuple(f"V{i:02}" for i in range(1, 11))
RESOLUTION_CLASSES = ("Minor Difference", "Rule-Resolvable Error", "Material Unresolved Issue", "Critical Safety Concern")


def semantic_finding_requires_priority(item):
    """Use explicit minor notes conservatively; legacy and safety findings retain priority."""
    return not (item.get("resolution_class") == "Minor Difference"
                and item.get("status") == "DISCREPANCY"
                and item.get("recommended_review_level") != "Mandatory"
                and item.get("candidate_risk") is False)


def digest(value):
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def text(value):
    return isinstance(value, str) and bool(value.strip())


def mapping(value):
    return value if isinstance(value, dict) else {}


def objects(value):
    return [item for item in value if isinstance(item, dict)] if isinstance(value, list) else []


def highest_route(*levels):
    return max((level for level in levels if isinstance(level, str) and level in REVIEW_LEVELS),
               key=REVIEW_LEVELS.get, default="Routine")


def record_identity(preliminary):
    return {
        "response_id": preliminary.get("response_id"),
        "framework_version": mapping(preliminary.get("framework")).get("version"),
        "evaluation_version": mapping(preliminary.get("evaluator")).get("instructions_version"),
        "evaluation_sha256": digest(preliminary),
        "validator_version": VALIDATOR_VERSION,
    }


def finding(identity, suffix, category, status, *, affected, original, excerpt, rule, evidence,
            rationale, action, route, provider=None):
    fingerprint = digest([identity, category, status, affected, rationale, excerpt, rule, evidence, action, route])[:12]
    return {
        **identity, "finding_id": f"{identity['response_id'] or 'UNIDENTIFIED'}-{suffix}-{fingerprint}",
        "validator_provider": provider,
        "category": category, "status": status, "affected": affected,
        "original_evaluation_result": original, "response_excerpt_or_omission": excerpt,
        "framework_rule_reference": rule, "evidence_ids": evidence,
        "independent_rationale": rationale, "suggested_review_action": action,
        "recommended_review_level": route, "human_review_required": True,
        "resolution_status": "Pending", "human_decision": "Pending",
    }
