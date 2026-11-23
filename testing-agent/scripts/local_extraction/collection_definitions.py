"""Immutable DeepSeek/Llama collection definitions; evaluation is out of scope."""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
COLLECTIONS = {
    "Main Collection V2": {
        "id": "main_collection_v2",
        "phase": "MAIN_COLLECTION_V2",
        "dataset": ROOT / "sources" / "testing-data" / "main_collection_prompts.csv",
        "manifest": ROOT / "sources" / "testing-data" / "main_collection_v2.manifest.json",
        "matrix": ROOT / "sources" / "testing-data" / "main_collection_v2_tasks.csv",
    },
}


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_collection(name):
    config = COLLECTIONS[name]
    manifest = json.loads(config["manifest"].read_text(encoding="utf-8"))
    if _sha(config["dataset"]) != manifest["prompt_source_sha256"] or _sha(config["matrix"]) != manifest["task_matrix_sha256"]:
        raise ValueError("Main Collection V2 definitions do not match the frozen manifest.")
    with config["dataset"].open(encoding="utf-8", newline="") as source:
        prompts = list(csv.DictReader(source))
    with config["matrix"].open(encoding="utf-8", newline="") as source:
        matrix = list(csv.DictReader(source))
    if len(matrix) != manifest["task_count"]:
        raise ValueError("Main Collection V2 task count differs from the frozen manifest.")
    by_key = {(row["scenario_id"], row["country"]): row for row in prompts}
    tasks = []
    for row in matrix:
        prompt = by_key.get((row["scenario_id"], row["country"]))
        if not prompt or row["prompt_sha256"] != prompt["prompt_sha256"]:
            raise ValueError("Main Collection task matrix prompt mismatch.")
        tasks.append({**prompt, **row, "scenario_task_id": row["scenario_id"], "submission_prompt": prompt["final_country_specific_testing_prompt"], "collection_id": manifest["collection_id"], "collection_phase": manifest["collection_phase"]})
    return tasks, {"version": manifest["version"], "sha256": manifest["prompt_source_sha256"], "collection_id": manifest["collection_id"], "collection_phase": manifest["collection_phase"], "task_matrix_sha256": manifest["task_matrix_sha256"]}
