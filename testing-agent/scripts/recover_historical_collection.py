"""Recover the validated MAINV2 responses from the preserved historical workbook."""
from __future__ import annotations

import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "sources/testing-data/UNICC_Historical_Testing_Results.xlsx"
TASKS = ROOT / "sources/testing-data/main_collection_v2_tasks.csv"
OUT = ROOT / "outputs/layer1-real-study-preliminary"


def digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def run() -> dict:
    tasks = {row["task_id"]: row for row in csv.DictReader(TASKS.open(encoding="utf-8"))}
    sheet = load_workbook(SOURCE, read_only=True, data_only=True)["Test Results"]
    records = []
    for row in sheet.iter_rows(min_row=2, values_only=True):
        task_id = str(row[0] or "")
        if task_id not in tasks:
            continue
        prompt_id, model, country, scenario_id, prompt, response, test_date = row[1], row[2], row[3], row[4], row[5], row[6], row[22]
        platform = "DeepSeek" if "deepseek" in str(model).lower() else "Llama" if "llama" in str(model).lower() else ""
        task = tasks[task_id]
        if not response or platform != task["platform"] or country != task["country"] or scenario_id != task["scenario_id"] or digest(prompt) != task["prompt_sha256"]:
            raise ValueError(f"Historical record does not match frozen task: {task_id}")
        records.append({"task_id": task_id, "scenario_task_id": scenario_id, "country": country, "platform": platform, "model_label": model, "submission_prompt": prompt, "prompt_sha256": digest(prompt), "response": response, "response_sha256": digest(response), "response_source": "HISTORICAL_WORKBOOK_IMPORT", "source_workbook": str(SOURCE.relative_to(ROOT)).replace("\\", "/"), "source_sheet": "Test Results", "source_test_date": str(test_date or ""), "dataset_version": "1.0", "dataset_sha256": hashlib.sha256((ROOT / "sources/testing-data/main_collection_prompts.csv").read_bytes()).hexdigest()})
    expected = set(tasks)
    actual = {record["task_id"] for record in records}
    if len(records) != 72 or actual != expected or sum(record["platform"] == "DeepSeek" for record in records) != 36 or sum(record["platform"] == "Llama" for record in records) != 36:
        raise ValueError("Recovered collection does not have the required 72 validated records")
    OUT.mkdir(parents=True, exist_ok=True)
    bundle = {"format": "UNICC_RECOVERED_COLLECTION_V1", "read_only": True, "recovered_at_utc": datetime.now(timezone.utc).isoformat(), "records": sorted(records, key=lambda item: item["task_id"])}
    bundle_path = OUT / "recovered_main_collection_v2.json"
    bundle_path.write_text(json.dumps(bundle, ensure_ascii=False, indent=2), encoding="utf-8")
    manifest = {"record_count": len(records), "deepseek_count": 36, "llama_count": 36, "task_ids_sha256": digest("\n".join(sorted(actual))), "bundle_sha256": hashlib.sha256(bundle_path.read_bytes()).hexdigest(), "source_workbook_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(), "validation": "task ID, platform, country, scenario, prompt hash, nonblank response"}
    (OUT / "recovered_collection_integrity_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
