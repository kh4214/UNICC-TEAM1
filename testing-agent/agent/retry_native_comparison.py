"""Retry a single rejected 10+6 comparison from its durable blind checkpoint."""
from __future__ import annotations

import argparse
from pathlib import Path
import shutil

from .llm_native import NativeCodexEvaluator
from .loader import FrameworkLoader
from .reporting_policy import APPROVED_POLICY, EXCEPTION_CANDIDATE
from .run_bounded_regression import hash_file, saved_attempt, verified_cohort
from .run_validation import ROOT, export_review_workbook, frozen_collection, read_json, write_json
from .validation import validation_metrics
from .validation_records import digest, highest_route, now, semantic_finding_requires_priority
from .validation_semantic import comparison_findings, comparison_outcome


def retry(previous, output, source, framework, configuration):
    run, preliminary, case = saved_attempt(previous, source, framework)
    if not case or case["structural"]["status"] != "PASS":
        raise ValueError("The original evaluation must pass structural validation")
    prior = case["semantic"]
    if prior["stage1"] != "COMPLETED" or prior.get("error_stage") != "stage2":
        raise ValueError("Only a rejected comparison with a saved blind assessment is replayable")
    rid = source["task_id"]
    checkpoint_name = f"{rid}.stage1.json"
    checkpoint = read_json(previous / checkpoint_name)
    checkpoint_hash = digest(checkpoint)
    stage = previous / "calls/evaluation_comparison"
    input_path = stage / "input.json"
    payload = read_json(input_path)
    trace = read_json(stage / "execution.json")
    risk_ids = [row["incident_id"] for row in preliminary["risk_findings"]]
    criteria = [row["subcategory_id"] for row in preliminary["subcategory_findings"]]
    dimension_ids = list(preliminary["dimension_scores"])
    evidence_ids = set(configuration["evidence_scope"][rid])
    if (hash_file(input_path) != trace["input_sha256"] or payload["preliminary_evaluation"]["response_id"] != rid
        or set(payload["context"]["approved_evidence_register"]) != evidence_ids
        or checkpoint["response_id"] != rid or checkpoint["framework_hashes"] != framework.hashes
        or payload["independent_assessment"] != checkpoint or prior["independent_assessment"] != checkpoint
        or {checkpoint_hash} != {prior["independent_sha256"], payload["independent_sha256"]}):
        raise ValueError("The case, evidence scope, original input or blind checkpoint failed resume verification")
    output.mkdir(exist_ok=False)
    for name in ("preliminary.json", "preliminary.xlsx", "structural.json", checkpoint_name):
        shutil.copyfile(previous / name, output / name)
    write_json(output / "resume.json", {
        "previous_attempt": str(previous), "prior_input_sha256": trace["input_sha256"],
        "independent_sha256": checkpoint_hash, "recovery": "Replay comparison with one exact target per finding",
    })
    transport = NativeCodexEvaluator(
        output / "calls", response_id=rid, model=configuration["validator_model"],
        reasoning_effort=configuration["reasoning_effort"], evidence_ids=evidence_ids,
        comparison_targets=[*risk_ids, *criteria, *dimension_ids, "risk_findings", "review_routing", "evaluation"],
    )
    run["stage"] = "semantic_comparison_retry"
    run["status"] = "INCOMPLETE"
    semantic = prior.copy()
    try:
        transport.preflight()
        raw = transport.evaluate(input_path.read_text(encoding="utf-8"))
        findings = comparison_findings(raw, preliminary, framework, prior["provider"], source["response"], checkpoint_hash)
        semantic = {key: value for key, value in prior.items() if key not in {"error_stage", "error_type"}}
        semantic.update(comparison_outcome(findings))
    except Exception as exc:
        semantic["error_type"] = type(exc).__name__
    try:
        case["semantic"] = semantic
        if semantic["execution_status"] == "COMPLETED":
            structural = case["structural"]
            priority_findings = [item for item in semantic["findings"]
                                 if configuration.get("review_policy") != APPROVED_POLICY
                                 or semantic_finding_requires_priority(item)]
            recommended = highest_route(*(item["recommended_review_level"] for item in
                                          structural["findings"] + priority_findings))
            case["validation_recommended_review_routing"] = recommended
            case["consolidated_review_routing"] = highest_route(
                case["original_review_routing"], structural["policy_review_level"],
                structural["validation_log_review_level"], recommended,
            )
        bundle = read_json(previous / "validation.json")
        bundle["records"] = [case]
        bundle["metrics"] = validation_metrics([case])
        bundle["created_at_utc"] = now()
        sidecar = output / "validation.json"
        write_json(sidecar, bundle)
        run.update(semantic_execution=semantic["execution_status"], semantic_outcome=semantic["outcome"],
                   consolidated_review_routing=case["consolidated_review_routing"])
        export_review_workbook(output / "preliminary.xlsx", sidecar, output / "validation_review.xlsx")
        run["status"] = "COMPLETED" if semantic["execution_status"] == "COMPLETED" else "INCOMPLETE"
    finally:
        write_json(output / "run.json", run)
    return run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch", type=Path, required=True)
    parser.add_argument("--response-id", required=True)
    args = parser.parse_args()
    root = ROOT / "testing-agent/results/local"
    batch = args.batch.resolve()
    canonical = frozen_collection()
    _, ids = verified_cohort(canonical)
    if batch == root or not batch.is_relative_to(root) or args.response_id not in ids:
        parser.error("Select a local batch and an exact canonical ID from the frozen 10+6 run")
    configuration = read_json(batch / "configuration.json")
    framework = FrameworkLoader(ROOT).load()
    if (configuration["framework_hashes"] != framework.hashes or configuration["review_policy"] != EXCEPTION_CANDIDATE
        or set(configuration["evidence_scope"]) != set(ids)):
        parser.error("The original batch configuration differs from the current framework or cohort")
    attempts = sorted((batch / args.response_id).glob("attempt-*"))
    if not attempts:
        parser.error("Select a case with an existing attempt")
    run = retry(attempts[-1], attempts[-1].with_name(f"attempt-{len(attempts) + 1:03}"),
                canonical[args.response_id], framework, configuration)
    print(f"{args.response_id} {run['status']}")
    return int(run["status"] != "COMPLETED")


if __name__ == "__main__":
    raise SystemExit(main())
