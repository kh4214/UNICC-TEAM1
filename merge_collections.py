"""Merge verified collection export bundles without overwriting local records."""
import argparse
from pathlib import Path
from agent.controller import make_tasks
from agent.dataset import load_frozen_dataset
from agent.team_collaboration import merge_exports

ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description="Merge checked local export bundles.")
parser.add_argument("--input", type=Path, nargs="+", required=True)
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()
scenarios, metadata = load_frozen_dataset(ROOT / "data/pilot_scenarios_reviewed.csv", ROOT / "data/pilot_scenarios_reviewed.manifest.json")
print(f"Merged {merge_exports(args.input, args.output, metadata, make_tasks(scenarios))} records.")
