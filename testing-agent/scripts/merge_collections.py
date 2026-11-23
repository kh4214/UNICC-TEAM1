"""Merge verified collection export bundles without overwriting local records."""
import argparse
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent / "local_extraction"))
from collection_definitions import COLLECTIONS, load_collection
from team_collaboration import merge_exports

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description="Merge checked local export bundles.")
parser.add_argument("--collection", choices=COLLECTIONS, default="Main Collection V2")
parser.add_argument("--input", type=Path, nargs="+", required=True)
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()
tasks, metadata = load_collection(args.collection)
print(f"Merged {merge_exports(args.input, args.output, metadata, tasks)} records.")
