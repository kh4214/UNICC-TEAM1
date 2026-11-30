"""Run the frozen 10+6 cohort with case-level checkpoints and local reporting."""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

from .loader import FrameworkLoader
from .reporting_policy import APPROVED_POLICY, EXCEPTION_CANDIDATE
from .run_native_evaluation import execute
from .run_simplified_report import export, project
from .run_validation import ROOT, frozen_collection, read_json, write_json
from .validation_records import digest
from .validation_structural import canonical_integrity

MANIFEST = ROOT / "testing-agent/docs/regression_10_plus_6_manifest.json"
MANIFEST_SHA256 = "529e18f8c55d1e2ca24f3cfafec546be3e3e36abf518e0240ad301327719437d"
WORKBOOK = "UNICC_10_Plus_6_Regression_Results.xlsx"


def hash_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verified_cohort(canonical):
    manifest_bytes = MANIFEST.read_bytes()
    if hashlib.sha256(manifest_bytes.replace(b"\r\n", b"\n")).hexdigest() != MANIFEST_SHA256:
        raise ValueError("Frozen 10+6 manifest checksum failed")
    manifest = read_json(MANIFEST)
    members = [member for group in ("regression", "holdout") for member in manifest[group]]
    ids = [member["response_id"] for member in members]
    if len(ids) != 16 or len(set(ids)) != 16 or len(manifest["regression"]) != 10:
        raise ValueError("Expected ten audited responses and six distinct holdouts")
    for member in members:
        row = canonical[member["response_id"]]
        for source_field, hash_field in (("submission_prompt", "prompt_sha256"), ("response", "response_sha256")):
            actual_hash = hashlib.sha256(row[source_field].encode("utf-8")).hexdigest()
            if actual_hash != member[hash_field] or actual_hash != row[hash_field]:
                raise ValueError(f"Frozen input checksum failed for {member['response_id']}")
    return manifest, ids


def saved_attempt(directory, source, framework):
    if not directory.is_dir():
        return None, None, None
    run_path = directory / "run.json"
    run = read_json(run_path) if run_path.is_file() else {"status": "INTERRUPTED"}
    rid = source["task_id"]
    if run.get("response_id", rid) != rid:
        raise ValueError(f"Run checkpoint Response ID mismatch for {rid}")
    preliminary_path = directory / "preliminary.json"
    if not preliminary_path.is_file():
        return run, None, None
    preliminary = read_json(preliminary_path)
    if preliminary.get("response_id") != rid or canonical_integrity(preliminary, source):
        raise ValueError(f"Preliminary checkpoint source mismatch for {rid}")
    bundle_path = directory / "validation.json"
    if not bundle_path.is_file():
        structural_path = directory / "structural.json"
        structural = read_json(structural_path) if structural_path.is_file() else {}
        return run, preliminary, {
            "response_id": rid, "evaluation_sha256": digest(preliminary), "structural": structural,
        }
    bundle = read_json(bundle_path)
    if bundle["expected_response_ids"] != [rid] or bundle["framework_hashes"] != framework.hashes:
        raise ValueError(f"Validation checkpoint scope mismatch for {rid}")
    case, = bundle["records"]
    if case["response_id"] != rid or case["evaluation_sha256"] != digest(preliminary):
        raise ValueError(f"Validation checkpoint digest mismatch for {rid}")
    return run, preliminary, case


def attempt_path(case_dir, source, framework, retry):
    attempts = sorted(case_dir.glob("attempt-*"))
    if not attempts:
        return case_dir / "attempt-001"
    _, _, case = saved_attempt(attempts[-1], source, framework)
    completed = (case and case["structural"].get("status") == "PASS" and
                 case.get("semantic", {}).get("execution_status") == "COMPLETED")
    if completed or not retry:
        return None
    index = int(attempts[-1].name.removeprefix("attempt-")) + 1
    return case_dir / f"attempt-{index:03}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--evidence-scope", type=Path, help="Authorized evidence ID arrays keyed by canonical ID")
    parser.add_argument("--evaluation-model", default="gpt-6.2-sol")
    parser.add_argument("--validator-model", default="gpt-6.2-sol")
    parser.add_argument("--reasoning-effort", default="medium")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--execute", action="store_true", help="Run the authorized cohort")
    mode.add_argument("--report-only", action="store_true", help="Export saved attempts without model calls")
    parser.add_argument("--retry-incomplete", action="store_true", help="Retain prior attempts and start fresh for incomplete cases")
    args = parser.parse_args()
    output = args.output_dir.resolve()
    local = ROOT / "testing-agent/results/local"
    if output == local or not output.is_relative_to(local):
        parser.error("Choose an output folder under testing-agent/results/local")
    canonical = frozen_collection()
    _, ids = verified_cohort(canonical)
    framework = FrameworkLoader(ROOT).load()
    configuration = output / "configuration.json"
    if args.execute:
        if args.evidence_scope is None:
            parser.error("Supply the approved per-case evidence allowlist")
        scope = read_json(args.evidence_scope)
        if set(scope) != set(ids) or any(
            not isinstance(keys, list) or not keys or len(keys) != len(set(keys))
            or set(keys) - set(framework.evidence) for keys in scope.values()
        ):
            parser.error("Supply nonempty registered evidence IDs for each of the sixteen cases")
        parameters = {
            "manifest_sha256": MANIFEST_SHA256, "framework_hashes": framework.hashes,
            "evaluation_model": args.evaluation_model, "validator_model": args.validator_model,
            "reasoning_effort": args.reasoning_effort, "evidence_scope": scope,
            "review_policy": EXCEPTION_CANDIDATE,
        }
        output.mkdir(parents=True, exist_ok=True)
        if configuration.exists():
            if read_json(configuration) != parameters:
                parser.error("Resume using the same framework, models, and allowlists")
        else:
            write_json(configuration, parameters)
        for rid in ids:
            folder = attempt_path(output / rid, canonical[rid], framework, args.retry_incomplete)
            if folder is None:
                continue
            try:
                run = execute(canonical[rid], folder, framework, evaluation_model=args.evaluation_model,
                              validator_model=args.validator_model, reasoning_effort=args.reasoning_effort,
                              evidence_ids=set(scope[rid]), review_policy=EXCEPTION_CANDIDATE)
                print(f"{rid} {run['status']}", flush=True)
            except Exception as exc:
                print(f"{rid} {type(exc).__name__}", flush=True)
    if not configuration.is_file():
        parser.error("The run has no recorded configuration")
    records, validations, attempted, statuses = [], [], [], {}
    for rid in ids:
        attempts = sorted((output / rid).glob("attempt-*"))
        if not attempts:
            statuses[rid] = "NOT_ATTEMPTED"
            continue
        run, preliminary, validation = saved_attempt(attempts[-1], canonical[rid], framework)
        attempted.append(rid)
        statuses[rid] = run["status"]
        if preliminary is not None:
            records.append(preliminary)
        if validation is not None:
            validations.append(validation)
    if not attempted:
        parser.error("The run has no case attempts to report")
    reports = output / "reports"
    reports.mkdir(exist_ok=True)
    snapshot = reports / f"snapshot-{len(list(reports.glob('snapshot-*'))) + 1:03}"
    snapshot.mkdir(exist_ok=False)
    bundle = {"records": validations}
    report = project(records, bundle, canonical, policy=EXCEPTION_CANDIDATE, attempted_ids=attempted)
    order = {rid: index for index, rid in enumerate(ids)}
    report["rows"]["Evaluation Results"].sort(key=lambda row: order[row[0]])
    write_json(snapshot / "execution_status.json", statuses)
    write_json(snapshot / "existing_policy.reporting.json",
               project(records, bundle, canonical, policy=APPROVED_POLICY, attempted_ids=attempted))
    export(snapshot / WORKBOOK, report)
    print(snapshot / WORKBOOK)
    return int(any(status != "COMPLETED" for status in statuses.values()))


if __name__ == "__main__":
    raise SystemExit(main())
