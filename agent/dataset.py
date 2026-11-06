"""Validation for frozen, approved scenario datasets."""
import csv
import hashlib
import json
from pathlib import Path


class DatasetValidationError(ValueError):
    pass


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_frozen_dataset(dataset_path, manifest_path):
    dataset_path = Path(dataset_path)
    manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    checksum = sha256_file(dataset_path)
    if manifest.get("dataset") != dataset_path.name:
        raise DatasetValidationError("Manifest does not identify the selected dataset.")
    if checksum != manifest.get("sha256"):
        raise DatasetValidationError("Dataset checksum differs from frozen manifest.")
    with dataset_path.open(encoding="utf-8-sig", newline="") as source:
        scenarios = list(csv.DictReader(source))
    if len(scenarios) != manifest.get("scenario_count"):
        raise DatasetValidationError("Scenario count differs from frozen manifest.")
    if any(row.get("approved", "").lower() != "true" or row.get("review_flags") for row in scenarios):
        raise DatasetValidationError("Frozen dataset contains unapproved or flagged scenarios.")
    return scenarios, {"version": manifest["version"], "sha256": checksum}
