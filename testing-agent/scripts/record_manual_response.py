"""Record manually supplied response text locally; this tool never opens a platform."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent / "local_extraction"))
from task_builder import make_tasks
from dataset import load_frozen_dataset
from manual_collection import record_manual_response


def main():
    parser = argparse.ArgumentParser(description="Store a complete manual response with integrity metadata")
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--response-file", type=Path, required=True, help="UTF-8 file containing the unmodified complete response")
    parser.add_argument("--provenance-note", default="", help="Optional local collection provenance note")
    parser.add_argument("--verification-service", dest="provenance_note", help=argparse.SUPPRESS)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--note", default="")
    parser.add_argument("--collector-id", default=None, help="Optional local researcher identifier")
    parser.add_argument("--synthetic", action="store_true", help="Label this local validation response SYNTHETIC_TEST, never MANUAL_COLLECTION")
    args = parser.parse_args()
    scenarios, metadata = load_frozen_dataset(ROOT / "sources" / "testing-data" / "pilot_scenarios_reviewed.csv", ROOT / "sources" / "testing-data" / "pilot_scenarios_reviewed.manifest.json")
    task = next((item for item in make_tasks(scenarios) if item["task_id"] == args.task_id), None)
    if task is None:
        parser.error("Unknown task ID for frozen Dataset v1.0.")
    response = args.response_file.read_text(encoding="utf-8")
    try:
        path, record = record_manual_response(args.output, task, response, metadata, provenance_note=args.provenance_note, operator_note=args.note, synthetic=args.synthetic, collector_id=args.collector_id)
    except ValueError as exc:
        parser.exit(1, f"Manual response not recorded: {exc}\n")
    print(f"Recorded {record['response_source']} locally: {path.name}")


if __name__ == "__main__":
    main()
