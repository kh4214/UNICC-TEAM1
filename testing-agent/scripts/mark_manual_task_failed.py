"""Record a local interrupted/blocked manual task; this tool never opens a platform."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent / "local_extraction"))
from task_builder import make_tasks
from dataset import load_frozen_dataset
from manual_collection import record_failed_task


def main():
    parser = argparse.ArgumentParser(description="Mark a manual collection task failed or interrupted")
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--reason", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--collector-id", default=None)
    args = parser.parse_args()
    scenarios, metadata = load_frozen_dataset(ROOT / "sources" / "testing-data" / "pilot_scenarios_reviewed.csv", ROOT / "sources" / "testing-data" / "pilot_scenarios_reviewed.manifest.json")
    task = next((item for item in make_tasks(scenarios) if item["task_id"] == args.task_id), None)
    if task is None:
        parser.error("Unknown task ID for frozen Dataset v1.0.")
    try:
        record_failed_task(args.output, task, metadata, args.reason, collector_id=args.collector_id)
    except ValueError as exc:
        parser.exit(1, f"Task not marked failed: {exc}\n")
    print(f"Marked task FAILED locally: {task['task_id']}")


if __name__ == "__main__":
    main()
