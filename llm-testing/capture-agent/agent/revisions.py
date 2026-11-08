"""Append-only correction records; originals are never overwritten."""
import json
from datetime import datetime, timezone
from pathlib import Path

from agent.records import save_response_record, verify_response_record


def revision_paths(output_dir, task_id):
    return sorted((Path(output_dir) / "revisions" / task_id).glob("revision-*.json"))


def active_record_path(output_dir, task_id):
    revisions = revision_paths(output_dir, task_id)
    return revisions[-1] if revisions else Path(output_dir) / f"{task_id}.json"


def active_record(output_dir, task_id):
    path = active_record_path(output_dir, task_id)
    verify_response_record(path)
    return json.loads(path.read_text(encoding="utf-8")), path


def correct_response(output_dir, task, response, dataset_metadata, *, reason, collector_id):
    if not reason or not reason.strip():
        raise ValueError("A correction reason is required.")
    original = Path(output_dir) / f"{task['task_id']}.json"
    if not original.exists():
        raise ValueError("No saved response exists to correct.")
    previous, _ = active_record(output_dir, task["task_id"])
    if response == previous["response"]:
        raise ValueError("Correction text is unchanged from the active response.")
    revision_number = len(revision_paths(output_dir, task["task_id"])) + 1
    revision_dir = Path(output_dir) / "revisions" / task["task_id"]
    revision_dir.mkdir(parents=True, exist_ok=True)
    revision_task = dict(task)
    path, record = save_response_record(revision_dir, revision_task, response, source=previous["response_source"], conditions={**previous.get("testing_conditions", {}), "correction_reason": reason.strip(), "corrects_response_sha256": previous["response_sha256"]}, dataset_metadata=dataset_metadata, collector_id=collector_id)
    target = revision_dir / f"revision-{revision_number:04d}.json"
    if target.exists():
        raise ValueError("A conflicting correction was saved; reload the active response before trying again.")
    record["revision"] = {"number": revision_number, "corrected_at_utc": datetime.now(timezone.utc).isoformat(), "collector_id": collector_id, "reason": reason.strip(), "previous_response_sha256": previous["response_sha256"]}
    target.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    path.unlink()
    return target, record
