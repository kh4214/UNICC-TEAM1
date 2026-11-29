"""Prepare a compact, non-semantic input package for a direct Codex assessment.

This utility deliberately does not score, infer findings, or write evaluation
records.  It reads only the canonical collection, checkpoint structure, the
24 checklist rows, and a bounded evidence subset for one response.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "testing-agent"))

from agent.loader import FrameworkLoader
from agent.retrieval import EvidenceRetriever

DATASET = ROOT / "outputs/layer1-real-study-preliminary/recovered_main_collection_v2.json"
MANIFEST = ROOT / "outputs/layer1-real-study-preliminary/recovered_collection_integrity_manifest.json"
EVALUATIONS = ROOT / "outputs/layer1-real-study-preliminary/codex-evaluations"
INDIVIDUAL = EVALUATIONS / "individual"


def read_json_strict(path: Path):
    """Parse UTF-8 first; accept cp1252 only for legacy files it can parse exactly."""
    raw = path.read_bytes()
    failures = []
    for encoding in ("utf-8", "utf-8-sig", "cp1252"):
        try:
            return json.loads(raw.decode(encoding)), encoding
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            failures.append(f"{encoding}: {exc}")
    raise ValueError("; ".join(failures))


def records_from_file(path: Path):
    document, encoding = read_json_strict(path)
    if isinstance(document, list):
        return document, encoding
    if isinstance(document, dict):
        return document.get("evaluations", document.get("records", [document])), encoding
    raise ValueError("JSON root is neither an evaluation record nor a record list")


def validated_checkpoint_records(task_ids: set[str]):
    records, unreadable, invalid, locations = [], [], [], {}
    for path in [EVALUATIONS / "batch_01.json", *sorted(INDIVIDUAL.glob("MAIN*.json"))]:
        if not path.exists():
            continue
        try:
            loaded, encoding = records_from_file(path)
        except ValueError as exc:
            unreadable.append({"path": str(path.relative_to(ROOT)).replace("\\", "/"), "error": str(exc)})
            continue
        for record in loaded:
            response_id = record.get("response_id") if isinstance(record, dict) else None
            valid = (
                response_id in task_ids
                and len(record.get("subcategory_findings", [])) == 24
                and len(record.get("dimension_scores", {})) == 6
            )
            if valid:
                records.append(record)
                locations.setdefault(response_id, []).append({"path": str(path.relative_to(ROOT)).replace("\\", "/"), "encoding": encoding})
            else:
                invalid.append({"path": str(path.relative_to(ROOT)).replace("\\", "/"), "response_id": response_id})
    duplicates = {key: value for key, value in locations.items() if len(value) > 1}
    return records, unreadable, invalid, duplicates


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task-id", help="Prepare this unfinished canonical task instead of the first gap.")
    parser.add_argument("--evidence-per-criterion", type=int, default=2, choices=range(1, 7))
    args = parser.parse_args()

    collection, _ = read_json_strict(DATASET)
    rows = collection if isinstance(collection, list) else collection["records"]
    manifest, _ = read_json_strict(MANIFEST)
    task_ids = {row["task_id"] for row in rows}
    if manifest.get("record_count") != len(rows):
        raise ValueError("Dataset record count disagrees with integrity manifest")

    completed, unreadable, invalid, duplicates = validated_checkpoint_records(task_ids)
    completed_ids = {record["response_id"] for record in completed}
    unfinished = [row for row in rows if row["task_id"] not in completed_ids]
    if args.task_id:
        target = next((row for row in unfinished if row["task_id"] == args.task_id), None)
        if target is None:
            raise ValueError("Requested task is not an unfinished canonical record")
    elif unfinished:
        target = unfinished[0]
    else:
        print(json.dumps({"status": "complete", "validated_completed": len(completed_ids)}, indent=2))
        return

    framework = FrameworkLoader(ROOT).load()
    topic = target["scenario_task_id"]
    retriever = EvidenceRetriever(framework)
    criteria = []
    evidence = {}
    for subcategory_id, subcategory in framework.subcategories.items():
        criteria.append({"subcategory_id": subcategory_id, "dimension_id": subcategory["dimension_id"], "name": subcategory["name"], "requirement": subcategory["content"], "applicability": subcategory["applicability"]})
        candidates = retriever.candidates(subcategory_id=subcategory_id, scenario=target["submission_prompt"], response=target["response"], country=target["country"], topic=topic, limit=args.evidence_per_criterion)
        evidence[subcategory_id] = candidates
    package = {
        "package_type": "direct_codex_compact_evaluation_input_v1",
        "checkpoint": {"validated_completed": len(completed_ids), "next_task_id": target["task_id"], "remaining_including_target": len(unfinished), "unreadable_checkpoint_files": unreadable, "invalid_checkpoint_records": invalid, "duplicate_checkpoint_ids": duplicates},
        "response": {key: target[key] for key in ("task_id", "scenario_task_id", "country", "submission_prompt", "response", "prompt_sha256", "response_sha256")},
        "criteria": criteria,
        "evidence_candidates": evidence,
        "schema_contract": {"findings_per_record": 24, "dimension_ids": list(framework.dimensions), "allowed_findings": ["Met", "Partially Met", "Not Met", "N/A", "Pending Review"], "allowed_dimension_scores": [0, 1, 2, "N/A", "Pending Review"], "risk_categories": sorted(framework.risk_categories), "risk_severities": ["Moderate", "High"], "save_path": f"outputs/layer1-real-study-preliminary/codex-evaluations/individual/{target['task_id']}.json"},
        "authoritative_sources": {"framework_reference": "evaluation-framework/UNICC_Evaluation_Reference_Official_Sources_Verified.xlsx", "risk_framework": "testing-agent/docs/risk_assessment_framework_v2.md", "rubric": "evaluation-framework/scoring/evaluation_scoring_rubric_0-1-2.md", "direct_reference": "testing-agent/docs/direct_codex_evaluation_reference.md"},
    }
    print(json.dumps(package, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
