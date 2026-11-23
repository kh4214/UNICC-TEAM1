"""Export local manual records to a portable, integrity-checked JSON bundle."""
import argparse
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent / "local_extraction"))
from collection_definitions import COLLECTIONS, load_collection
from team_collaboration import export_collection

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description="Export local DeepSeek/Llama collection records; keep the result out of Git.")
parser.add_argument("--collection", choices=COLLECTIONS, default="Main Collection V2")
parser.add_argument("--input", type=Path, required=True)
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()
_, metadata = load_collection(args.collection)
print(export_collection(args.input, args.output, metadata))
