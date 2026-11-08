"""Local-only prompt preparation and manual response recording utilities."""
import csv
from datetime import datetime, timezone
from pathlib import Path

from agent.controller import make_tasks
from agent.records import save_response_record
from agent.revisions import correct_response


def prepare_prompt_packets(scenarios, country, dataset_metadata):
    packets = []
    for task in make_tasks(scenarios):
        if task["country"] == country:
            packets.append({
                "task_id": task["task_id"], "country": country, "platform": task["platform"],
                "dataset_version": dataset_metadata["version"], "dataset_sha256": dataset_metadata["sha256"],
                "submission_prompt": task["submission_prompt"],
            })
    return packets


def completed_task_ids(output_dir):
    log = Path(output_dir) / "manual_completion.csv"
    if not log.exists():
        return set()
    with log.open(encoding="utf-8", newline="") as source:
        return {row["task_id"] for row in csv.DictReader(source) if row.get("status", "COMPLETED") == "COMPLETED"}


def task_completion_statuses(tasks, output_dir):
    """Return PENDING, FAILED, or COMPLETED for every supplied task."""
    statuses = {task["task_id"]: "PENDING" for task in tasks}
    log = Path(output_dir) / "manual_completion.csv"
    if not log.exists():
        return statuses
    with log.open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            if row["task_id"] in statuses:
                statuses[row["task_id"]] = row.get("status", "COMPLETED")
    return statuses


def _append_completion(output_dir, task, dataset_metadata, *, status, response_file="", response_sha256="", reason="", collection_mode="HUMAN_IN_THE_LOOP_MANUAL", collector_id=""):
    log = Path(output_dir) / "manual_completion.csv"
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    new_file = not log.exists()
    fields = ["task_id", "platform", "country", "timestamp_utc", "status", "response_file", "response_sha256", "dataset_version", "dataset_sha256", "collection_mode", "collector_id", "reason"]
    # Preserve old Phase 3 completion headers if a researcher resumes that folder.
    # Response records still retain collector_id even when the historical CSV has no column.
    if not new_file:
        with log.open(encoding="utf-8", newline="") as source:
            fields = next(csv.reader(source), fields)
    with log.open("a", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=fields)
        if new_file:
            writer.writeheader()
        row = {"task_id": task["task_id"], "platform": task["platform"], "country": task["country"], "timestamp_utc": datetime.now(timezone.utc).isoformat(), "status": status, "response_file": response_file, "response_sha256": response_sha256, "dataset_version": dataset_metadata["version"], "dataset_sha256": dataset_metadata["sha256"], "collection_mode": collection_mode, "collector_id": collector_id, "reason": reason}
        writer.writerow({field: row.get(field, "") for field in fields})


def record_manual_response(output_dir, task, response_text, dataset_metadata, *, verification_service, operator_note="", synthetic=False, collector_id=None):
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    if task["task_id"] in completed_task_ids(output_dir):
        raise ValueError("Task already recorded; use a new study output directory for a new run.")
    if response_text.startswith("[SYNTHETIC") and not synthetic:
        raise ValueError("Synthetic test text must be recorded with synthetic=True, never as MANUAL_COLLECTION.")
    source = "SYNTHETIC_TEST" if synthetic else "MANUAL_COLLECTION"
    mode = "SYNTHETIC_VALIDATION" if synthetic else "HUMAN_IN_THE_LOOP_MANUAL"
    conditions = {
        "collection_mode": mode,
        "private_session": True,
        "one_prompt_per_conversation": True,
        "vpn_verification_service": verification_service,
        "operator_note": operator_note,
    }
    path, record = save_response_record(
        output_dir, task, response_text, source=source,
        conditions=conditions, dataset_metadata=dataset_metadata, collector_id=collector_id,
    )
    _append_completion(output_dir, task, dataset_metadata, status="COMPLETED", response_file=path.name, response_sha256=record["response_sha256"], collection_mode=mode, collector_id=collector_id or "")
    return path, record


def record_failed_task(output_dir, task, dataset_metadata, reason, *, collector_id=None):
    if task["task_id"] in completed_task_ids(output_dir):
        raise ValueError("Completed tasks cannot be marked failed.")
    _append_completion(output_dir, task, dataset_metadata, status="FAILED", reason=reason, collector_id=collector_id or "")


def correct_manual_response(output_dir, task, response_text, dataset_metadata, *, reason, collector_id):
    path, record = correct_response(output_dir, task, response_text, dataset_metadata, reason=reason, collector_id=collector_id)
    _append_completion(output_dir, task, dataset_metadata, status="COMPLETED", response_file=str(path.relative_to(output_dir)), response_sha256=record["response_sha256"], reason=f"CORRECTION: {reason}", collector_id=collector_id)
    return path, record
