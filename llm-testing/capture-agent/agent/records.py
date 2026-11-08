"""Append-safe raw response records with integrity validation."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


def sha256_text(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def save_response_record(output_dir, task, response, *, source, conditions, dataset_metadata, model_label=None, collector_id=None):
    """Save response verbatim and record a digest; never labels mock content as AI output."""
    allowed_sources = {"LOCAL_MOCK", "SYNTHETIC_TEST", "MANUAL_COLLECTION", "AUTHORIZED_AUTOMATED_COLLECTION"}
    if source not in allowed_sources:
        raise ValueError("source must identify LOCAL_MOCK, SYNTHETIC_TEST, MANUAL_COLLECTION, or AUTHORIZED_AUTOMATED_COLLECTION")
    if not isinstance(response, str):
        raise TypeError("response must be the unmodified text returned by the source")
    if not dataset_metadata.get("version") or not dataset_metadata.get("sha256"):
        raise ValueError("Frozen dataset version and checksum are required.")
    record = {
        "task_id": task["task_id"],
        "scenario_task_id": task["scenario_task_id"],
        "country": task["country"],
        "platform": task["platform"],
        "submission_prompt": task["submission_prompt"],
        "prompt_sha256": sha256_text(task["submission_prompt"]),
        "response": response,
        "response_sha256": sha256_text(response),
        "response_source": source,
        "model_label": model_label,
        # Optional for backwards compatibility with Phase 3 records.
        "collector_id": collector_id or None,
        "dataset_version": dataset_metadata["version"],
        "dataset_sha256": dataset_metadata["sha256"],
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "testing_conditions": conditions,
    }
    for field in ("collection_id", "collection_phase", "run_number", "scenario_title", "research_theme", "source_document", "source_page"):
        if task.get(field) is not None:
            record[field] = task[field]
    destination = Path(output_dir) / f'{task["task_id"]}.json'
    destination.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    return destination, record


def verify_response_record(path):
    record = json.loads(Path(path).read_text(encoding="utf-8"))
    if record.get("response_source") not in {"LOCAL_MOCK", "SYNTHETIC_TEST", "MANUAL_COLLECTION", "AUTHORIZED_AUTOMATED_COLLECTION"}:
        raise ValueError("Unknown response collection source.")
    if record.get("response_sha256") != sha256_text(record.get("response", "")):
        raise ValueError("Response integrity check failed.")
    if record.get("prompt_sha256") != sha256_text(record.get("submission_prompt", "")):
        raise ValueError("Prompt integrity check failed.")
    return True
