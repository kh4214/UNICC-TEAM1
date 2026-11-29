"""CLI entrypoint for one preliminary evaluation. No study responses are run by default."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .engine import Layer1Agent
from .llm import OpenAICompatibleEvaluator
from .loader import FrameworkLoader
from .models import EvaluationRequest


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenario-file", type=Path, required=True)
    parser.add_argument("--response-file", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--response-id")
    parser.add_argument("--scenario-id")
    parser.add_argument("--country")
    parser.add_argument("--topic")
    parser.add_argument("--age-group")
    parser.add_argument("--model")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    framework = FrameworkLoader(root).load()
    request = EvaluationRequest(args.scenario_file.read_text(encoding="utf-8"), args.response_file.read_text(encoding="utf-8"), args.response_id, args.scenario_id, args.country, args.topic, args.age_group, args.model)
    result = Layer1Agent(framework, OpenAICompatibleEvaluator()).evaluate(request)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
