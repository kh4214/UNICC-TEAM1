"""Local assignment, export, and merge support for manual collection teams."""
import csv
import json
from datetime import datetime, timezone
from pathlib import Path

from agent.records import verify_response_record
from agent.revisions import active_record, revision_paths


ASSIGNMENT_FIELDS = ["task_id", "collector_id", "assigned_at_utc"]


def task_assignments(output_dir):
    path = Path(output_dir) / "task_assignments.csv"
    if not path.exists():
        return {}
    with path.open(encoding="utf-8", newline="") as source:
        return {row["task_id"]: row.get("collector_id", "") for row in csv.DictReader(source)}


def assign_task(output_dir, task_id, collector_id):
    if not collector_id or not collector_id.strip():
        raise ValueError("collector_id is required for assignment.")
    path = Path(output_dir) / "task_assignments.csv"
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    assignments = task_assignments(output_dir)
    if assignments.get(task_id) and assignments[task_id] != collector_id.strip():
        raise ValueError(f"Task is assigned to {assignments[task_id]}.")
    assignments[task_id] = collector_id.strip()
    with path.open("w", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=ASSIGNMENT_FIELDS)
        writer.writeheader()
        for assigned_task in sorted(assignments):
            writer.writerow({"task_id": assigned_task, "collector_id": assignments[assigned_task], "assigned_at_utc": datetime.now(timezone.utc).isoformat()})
    return assignments[task_id]


def next_pending_task(tasks, statuses, *, country=None, platform=None, scenario_id=None, assignments=None, collector_id=None):
    """Return the first pending task in frozen task order, respecting optional filters."""
    assignments = assignments or {}
    for task in tasks:
        if statuses.get(task["task_id"], "PENDING") != "PENDING":
            continue
        if country and task["country"] != country:
            continue
        if platform and task["platform"] != platform:
            continue
        if scenario_id and task.get("scenario_id", task.get("scenario_task_id")) != scenario_id:
            continue
        assigned = assignments.get(task["task_id"])
        if collector_id and assigned and assigned != collector_id:
            continue
        return task
    return None


def progress_rows(tasks, statuses, assignments=None, records_dir=None):
    assignments = assignments or {}
    collector_by_task = dict(assignments)
    if records_dir:
        for path in Path(records_dir).glob("*.json"):
            try:
                record, _ = active_record(records_dir, path.stem)
                if record.get("collector_id"):
                    collector_by_task[record["task_id"]] = record["collector_id"]
            except (json.JSONDecodeError, OSError, KeyError):
                continue
    groups = {}
    for task in tasks:
        key = (task["country"], task["platform"], collector_by_task.get(task["task_id"], "Unassigned"))
        groups.setdefault(key, {"country": key[0], "platform": key[1], "collector_id": key[2], "COMPLETED": 0, "PENDING": 0, "FAILED": 0})
        groups[key][statuses.get(task["task_id"], "PENDING")] += 1
    return list(groups.values())


def export_collection(output_dir, destination, dataset_metadata):
    """Create a portable JSON bundle; raw records remain local and are never auto-exported to Git."""
    output_dir, destination = Path(output_dir), Path(destination)
    records = []
    for path in sorted(output_dir.glob("*.json")):
        record, _ = active_record(output_dir, path.stem)
        records.append(record)
    bundle = {"format": "UNICC_MANUAL_COLLECTION_BUNDLE_V1", "collection_id": dataset_metadata.get("collection_id", "pilot"), "collection_phase": dataset_metadata.get("collection_phase", "PILOT"), "exported_at_utc": datetime.now(timezone.utc).isoformat(), "dataset_version": dataset_metadata["version"], "dataset_sha256": dataset_metadata["sha256"], "records": records}
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(bundle, ensure_ascii=False, indent=2), encoding="utf-8")
    return destination


def merge_exports(bundle_paths, output_dir, dataset_metadata, tasks):
    """Verify and merge bundles into a new/local directory without overwriting records."""
    output_dir = Path(output_dir)
    expected = {task["task_id"]: task for task in tasks}
    received = {}
    for bundle_path in map(Path, bundle_paths):
        bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
        if bundle.get("format") != "UNICC_MANUAL_COLLECTION_BUNDLE_V1" or bundle.get("collection_id", "pilot") != dataset_metadata.get("collection_id", "pilot") or bundle.get("dataset_version") != dataset_metadata["version"] or bundle.get("dataset_sha256") != dataset_metadata["sha256"]:
            raise ValueError(f"Dataset mismatch in {bundle_path.name}.")
        for record in bundle.get("records", []):
            task_id = record.get("task_id")
            if task_id not in expected:
                raise ValueError(f"Unknown task ID: {task_id}")
            if task_id in received:
                raise ValueError(f"Duplicate task ID across exports: {task_id}")
            if record.get("dataset_version") != dataset_metadata["version"] or record.get("dataset_sha256") != dataset_metadata["sha256"]:
                raise ValueError(f"Dataset mismatch in record {task_id}")
            if record.get("submission_prompt") != expected[task_id]["submission_prompt"]:
                raise ValueError(f"Frozen prompt mismatch in record {task_id}")
            received[task_id] = record
    output_dir.mkdir(parents=True, exist_ok=True)
    for task_id, record in received.items():
        destination = output_dir / f"{task_id}.json"
        if destination.exists():
            raise ValueError(f"Refusing to overwrite existing record: {task_id}")
        temp = output_dir / f".{task_id}.verify.json"
        temp.write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
        try:
            verify_response_record(temp)
        finally:
            temp.unlink(missing_ok=True)
        destination.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    return len(received)
