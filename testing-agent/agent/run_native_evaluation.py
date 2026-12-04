"""Run one canonical UNICC response through ChatGPT-authenticated native Codex."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .engine import Layer1Agent
from .exporter import export_to_template
from .llm_native import NativeCodexEvaluator
from .loader import FrameworkLoader
from .models import EvaluationRequest
from .reporting_policy import APPROVED_POLICY, POLICIES
from .run_validation import ROOT, export_review_workbook, frozen_collection, write_json
from .validation import run_validation
from .validation_structural import validate_record
from .validation_workbook import read_workbook_checks


def execute(source, output, framework, *, evaluation_model, validator_model, reasoning_effort, evidence_ids,
            review_policy=APPROVED_POLICY):
    if not evidence_ids or evidence_ids - set(framework.evidence):
        raise ValueError("Supply a nonempty set of approved evidence IDs")
    output.mkdir(parents=True, exist_ok=False)
    rid = source["task_id"]
    run = {"response_id": rid, "method": "codex-cli-chatgpt", "status": "ERROR",
           "stage": "preflight", "human_validation_status": "Pending",
           "structural_status": "NOT_RUN", "semantic_execution": "NOT_RUN", "semantic_outcome": None}
    try:
        evaluator = NativeCodexEvaluator(output / "calls", response_id=rid, model=evaluation_model,
                                         reasoning_effort=reasoning_effort, evidence_ids=evidence_ids)
        validator = NativeCodexEvaluator(output / "calls", response_id=rid, model=validator_model,
                                         reasoning_effort=reasoning_effort, evidence_ids=evidence_ids)
        evaluator.preflight()
        validator.configuration["cli_version"] = evaluator.configuration["cli_version"]
        request = EvaluationRequest(
            source["submission_prompt"], source["response"], rid, source["scenario_task_id"],
            source["country"], source["scenario_task_id"], model=source["model_label"],
        )
        run["stage"] = "evaluation"
        preliminary = Layer1Agent(framework, evaluator).evaluate(request)
        write_json(output / "preliminary.json", preliminary)
        run["stage"] = "structural_validation"
        structure = validate_record(preliminary, source, framework)
        write_json(output / "structural.json", structure)
        run["structural_status"] = structure["status"]
        if structure["status"] != "PASS":
            run["status"] = "STRUCTURAL_FAIL"
            return run
        run["stage"] = "preliminary_workbook"
        workbook = output / "preliminary.xlsx"
        export_to_template(preliminary, workbook)
        run["stage"] = "semantic_validation"
        bundle = run_validation(
            [preliminary], {rid: source}, {rid}, framework,
            workbook=read_workbook_checks(workbook), provider=validator,
            save_independent=lambda value: write_json(output / f"{rid}.stage1.json", value),
            review_policy=review_policy,
        )
        sidecar = output / "validation.json"
        write_json(sidecar, bundle)
        case = bundle["records"][0]
        run.update(
            structural_status=case["structural"]["status"],
            semantic_execution=case["semantic"]["execution_status"],
            semantic_outcome=case["semantic"]["outcome"],
            original_review_routing=case["original_review_routing"],
            consolidated_review_routing=case["consolidated_review_routing"],
        )
        run["stage"] = "review_workbook"
        export_review_workbook(workbook, sidecar, output / "validation_review.xlsx")
        run["status"] = (
            "COMPLETED" if run["structural_status"] == "PASS" and run["semantic_execution"] == "COMPLETED"
            else "INCOMPLETE"
        )
        return run
    except Exception as exc:
        run["error_type"] = type(exc).__name__
        raise
    finally:
        write_json(output / "run.json", run)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-id", required=True)
    parser.add_argument("--evaluation-model", required=True)
    parser.add_argument("--validator-model", required=True)
    parser.add_argument("--reasoning-effort", default="medium")
    parser.add_argument("--review-policy", choices=POLICIES, default=APPROVED_POLICY)
    parser.add_argument("--evidence-id", action="append", required=True, help="Approved evidence ID to disclose, repeat as needed")
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    root = ROOT / "testing-agent/results/local"
    output = args.output_dir.resolve()
    if not output.is_relative_to(root) or output == root:
        parser.error("Choose a new directory under testing-agent/results/local")
    source = frozen_collection().get(args.response_id)
    if source is None:
        parser.error("Select an exact canonical Response ID")
    result = execute(
        source, output, FrameworkLoader(ROOT).load(), evaluation_model=args.evaluation_model,
        validator_model=args.validator_model, reasoning_effort=args.reasoning_effort, evidence_ids=set(args.evidence_id),
        review_policy=args.review_policy,
    )
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "COMPLETED" else 2


if __name__ == "__main__":
    raise SystemExit(main())
