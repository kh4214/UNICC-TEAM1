"""Freeze a deterministic, validated allocation for parallel Layer 1 evaluation."""
from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/layer1-real-study-preliminary"
DATASET = BASE / "recovered_main_collection_v2.json"
INTEGRITY = BASE / "recovered_collection_integrity_manifest.json"
EVALUATIONS = BASE / "codex-evaluations"
OUTPUT = BASE / "parallel-evaluation"
WORKERS = ("owner", "teammate_a", "teammate_b")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path: Path):
    raw = path.read_bytes()
    for encoding in ("utf-8", "utf-8-sig", "cp1252"):
        try:
            return json.loads(raw.decode(encoding))
        except (UnicodeDecodeError, json.JSONDecodeError):
            pass
    raise ValueError(f"Unreadable JSON: {path}")


def records(path: Path):
    item = load_json(path)
    if isinstance(item, list):
        return item
    return item.get("evaluations", item.get("records", [item]))


def completed_ids(canonical_ids: set[str]):
    valid, invalid, unreadable, locations = set(), [], [], defaultdict(list)
    paths = [EVALUATIONS / "batch_01.json", *sorted((EVALUATIONS / "individual").glob("MAIN*.json"))]
    for path in paths:
        if not path.exists():
            continue
        try:
            loaded = records(path)
        except ValueError as error:
            unreadable.append({"path": str(path.relative_to(ROOT)).replace("\\", "/"), "error": str(error)})
            continue
        for record in loaded:
            task_id = record.get("response_id") if isinstance(record, dict) else None
            is_valid = task_id in canonical_ids and len(record.get("subcategory_findings", [])) == 24 and len(record.get("dimension_scores", {})) == 6
            if not is_valid:
                invalid.append({"path": str(path.relative_to(ROOT)).replace("\\", "/"), "response_id": task_id})
                continue
            valid.add(task_id)
            locations[task_id].append(str(path.relative_to(ROOT)).replace("\\", "/"))
    duplicates = {task_id: paths for task_id, paths in locations.items() if len(paths) > 1}
    return valid, invalid, unreadable, duplicates, locations


def allocate(rows):
    """Greedy deterministic allocation balancing country, scenario, and platform."""
    assignments, totals = defaultdict(list), Counter()
    country, scenario, platform = defaultdict(Counter), defaultdict(Counter), defaultdict(Counter)
    rows = sorted(rows, key=lambda row: (row["country"], row["scenario_task_id"], row["model_label"], row["task_id"]))
    for row in rows:
        owner = min(WORKERS, key=lambda worker: (totals[worker], country[worker][row["country"]], scenario[worker][row["scenario_task_id"]], platform[worker][row["model_label"]], WORKERS.index(worker)))
        assignments[owner].append(row)
        totals[owner] += 1
        country[owner][row["country"]] += 1
        scenario[owner][row["scenario_task_id"]] += 1
        platform[owner][row["model_label"]] += 1
    return assignments


def main():
    collection, integrity = load_json(DATASET), load_json(INTEGRITY)
    rows = collection if isinstance(collection, list) else collection["records"]
    if integrity.get("record_count") != len(rows) or integrity.get("bundle_sha256", "").lower() != sha256(DATASET):
        raise ValueError("Canonical dataset does not match its integrity manifest")
    canonical_ids = {row["task_id"] for row in rows}
    completed, invalid, unreadable, duplicates, locations = completed_ids(canonical_ids)
    if invalid or unreadable or duplicates:
        raise ValueError("Cannot freeze allocation with invalid, unreadable, or duplicate completed checkpoints")
    remaining = [row for row in rows if row["task_id"] not in completed]
    allocation = allocate(remaining)
    allocated = {row["task_id"] for entries in allocation.values() for row in entries}
    if allocated != {row["task_id"] for row in remaining} or len(allocated) != len(remaining):
        raise ValueError("Allocation does not exactly cover the unfinished canonical set")
    if max(map(len, allocation.values())) - min(map(len, allocation.values())) > 1:
        raise ValueError("Allocation is not evenly balanced")
    framework = ROOT / "evaluation-framework/UNICC_Evaluation_Reference_Official_Sources_Verified.xlsx"
    reference = ROOT / "testing-agent/docs/direct_codex_evaluation_reference.md"
    checkpoint_manifest = {
        "completed_task_ids": sorted(completed),
        "records": [{"task_id": task_id, "path": locations[task_id][0], "sha256": sha256(ROOT / locations[task_id][0])} for task_id in sorted(completed)],
    }
    manifest = {
        "allocation_version": "parallel-layer1-v1",
        "status": "Frozen",
        "allocation_method": "deterministic greedy balancing by total load, country, scenario, and platform; lexical worker tie-break",
        "canonical_dataset": {"path": str(DATASET.relative_to(ROOT)).replace("\\", "/"), "sha256": sha256(DATASET), "record_count": len(rows)},
        "integrity_manifest": {"path": str(INTEGRITY.relative_to(ROOT)).replace("\\", "/"), "sha256": sha256(INTEGRITY)},
        "framework_reference": {"path": str(framework.relative_to(ROOT)).replace("\\", "/"), "sha256": sha256(framework)},
        "compact_reference": {"path": str(reference.relative_to(ROOT)).replace("\\", "/"), "sha256": sha256(reference)},
        "completed_set": {"count": len(completed), "sha256": hashlib.sha256(json.dumps(checkpoint_manifest, sort_keys=True).encode()).hexdigest(), "records": checkpoint_manifest["records"]},
        "validation": {"invalid_checkpoint_records": invalid, "unreadable_checkpoint_files": unreadable, "duplicate_checkpoint_ids": duplicates, "allocated_equals_unfinished": True},
        "workers": [],
    }
    for worker in WORKERS:
        directory = OUTPUT / worker / "individual"
        directory.mkdir(parents=True, exist_ok=True)
        task_entries = []
        for row in sorted(allocation[worker], key=lambda entry: entry["task_id"]):
            task_entries.append({"task_id": row["task_id"], "assigned_worker": worker, "country": row["country"], "topic": row["scenario_task_id"], "platform": row["model_label"], "assignment_status": "Assigned", "expected_output": f"outputs/layer1-real-study-preliminary/parallel-evaluation/{worker}/individual/{row['task_id']}.json"})
        (OUTPUT / worker / "completed_task_ids.json").write_text(json.dumps([], indent=2) + "\n", encoding="utf-8")
        manifest["workers"].append({"worker_id": worker, "task_count": len(task_entries), "completed_checkpoint": f"outputs/layer1-real-study-preliminary/parallel-evaluation/{worker}/completed_task_ids.json", "tasks": task_entries})
    (OUTPUT / "task_allocation_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"completed": len(completed), "remaining": len(remaining), "allocation": {worker: len(allocation[worker]) for worker in WORKERS}}, indent=2))


if __name__ == "__main__":
    main()
