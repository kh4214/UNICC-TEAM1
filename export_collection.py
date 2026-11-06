"""Export local manual records to a portable, integrity-checked JSON bundle."""
import argparse
from pathlib import Path
from agent.dataset import load_frozen_dataset
from agent.team_collaboration import export_collection

ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description="Export local manual collection records; keep the result out of Git.")
parser.add_argument("--input", type=Path, required=True)
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()
_, metadata = load_frozen_dataset(ROOT / "data/pilot_scenarios_reviewed.csv", ROOT / "data/pilot_scenarios_reviewed.manifest.json")
print(export_collection(args.input, args.output, metadata))
