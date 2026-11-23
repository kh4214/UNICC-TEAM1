"""Create local prompt packets only; this tool never opens a platform."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent / "local_extraction"))
from dataset import load_frozen_dataset
from manual_collection import prepare_prompt_packets


def main():
    parser = argparse.ArgumentParser(description="Prepare frozen prompts for human-in-the-loop collection")
    parser.add_argument("--country", choices=["Kenya", "Nigeria", "Sierra Leone"], required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    scenarios, metadata = load_frozen_dataset(ROOT / "sources" / "testing-data" / "pilot_scenarios_reviewed.csv", ROOT / "sources" / "testing-data" / "pilot_scenarios_reviewed.manifest.json")
    args.output.write_text(json.dumps(prepare_prompt_packets(scenarios, args.country, metadata), ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Prepared 12 local prompt packets for {args.country}; no platform accessed.")


if __name__ == "__main__":
    main()
