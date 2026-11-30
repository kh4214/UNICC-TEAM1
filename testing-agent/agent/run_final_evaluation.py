"""Execute or verify the frozen 72-response UNICC release."""
from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path

from .loader import FrameworkLoader
from .reporting_policy import APPROVED_POLICY
from .retry_native_comparison import retry
from .run_bounded_regression import attempt_path, saved_attempt
from .run_native_evaluation import execute
from .run_simplified_report import export, project
from .run_validation import FROZEN, ROOT, frozen_collection, read_json, write_json
from .validation import validation_metrics
from .validation_records import VALIDATOR_VERSION, digest, now, text
from .validation_semantic import blind_human_packet

MANIFEST = ROOT / "testing-agent/docs/UNICC_Final_Release_Manifest.json"
SCOPE = ROOT / "testing-agent/docs/final_native_evidence_scope.json"
RESULTS = ROOT / "testing-agent/results/local"
WORKBOOK = "UNICC_Final_72_Evaluation_Results.xlsx"


def verify_release(manifest_path=MANIFEST):
    manifest = read_json(manifest_path)
    for item in manifest["files"]:
        path = (ROOT / item["path"]).resolve()
        if not path.is_relative_to(ROOT):
            raise ValueError("Release manifest contains a path outside the package")
        data = path.read_bytes()
        if item["hash_mode"] == "utf8-lf":
            data = data.replace(b"\r\n", b"\n")
        if hashlib.sha256(data).hexdigest() != item["sha256"]:
            raise ValueError(f"Release checksum mismatch: {item['path']}")
    canonical = frozen_collection()
    source_manifest = read_json(FROZEN / "recovered_collection_integrity_manifest.json")
    if len(canonical) != 72:
        raise ValueError("The final release requires 72 canonical IDs")
    for rid, row in canonical.items():
        valid_id = rid.startswith(f"MAINV2-{row['scenario_task_id']}-")
        for field, key in (("submission_prompt", "prompt_sha256"), ("response", "response_sha256")):
            value = row[field]
            if not text(value) or hashlib.sha256(value.encode("utf-8")).hexdigest() != row[key]:
                raise ValueError(f"Canonical input checksum mismatch: {rid}")
        if not valid_id:
            raise ValueError(f"Canonical ID does not match its scenario: {rid}")
    if source_manifest["record_count"] != len(canonical):
        raise ValueError("Frozen collection inventory mismatch")
    if hashlib.sha256("\n".join(sorted(canonical)).encode()).hexdigest() != source_manifest["task_ids_sha256"]:
        raise ValueError("Canonical Response ID inventory checksum mismatch")
    framework = FrameworkLoader(ROOT).load()
    scope = validate_scope(default_scope(canonical), canonical, framework)
    return manifest, canonical, framework, scope


def default_scope(canonical):
    by_context = read_json(SCOPE)
    return {rid: by_context[case["country"]][case["scenario_task_id"]] for rid, case in canonical.items()}


def validate_scope(scope, canonical, framework):
    if not isinstance(scope, dict) or set(scope) != set(canonical):
        raise ValueError("Evidence scope must give an explicit list for all 72 canonical IDs")
    for rid, ids in scope.items():
        if (not isinstance(ids, list) or not ids or not all(isinstance(key, str) for key in ids)
                or len(ids) != len(set(ids)) or set(ids) - framework.evidence.keys()):
            raise ValueError(f"Invalid evidence scope for {rid}")
        country = canonical[rid]["country"].casefold()
        for key in ids:
            countries = {value.strip().casefold() for value in framework.evidence[key]["Country"].split(";")}
            if not countries & {country, "all", "universal"}:
                raise ValueError(f"Evidence {key} is outside the recorded jurisdiction for {rid}")
    return {rid: sorted(ids) for rid, ids in scope.items()}


def authorized_configuration(path, manifest, canonical, framework, default):
    if path is None:
        raise ValueError("Hosted use requires a recorded full-study authorization file")
    approval = read_json(path)
    if (not isinstance(approval, dict) or approval.get("release") != manifest["release"]
        or approval.get("payload_commit") != manifest["payload_commit"]
        or approval.get("authorized_response_count") != 72
        or approval.get("approved_for_hosted_processing") is not True
        or not all(text(approval.get(key)) for key in
                   ("authorization_reference", "workspace", "evaluation_model", "validator_model"))):
        raise ValueError("Authorization must cover this frozen release, all 72 cases, the workspace and both models")
    evidence = approval.get("evidence_scope")
    scope = default if evidence == "frozen-default" else validate_scope(evidence, canonical, framework)
    return {
        "release": manifest["release"], "payload_commit": manifest["payload_commit"],
        "approval_sha256": digest(approval), "framework_hashes": framework.hashes,
        "review_policy": APPROVED_POLICY, "evidence_scope": scope, "reasoning_effort": "medium",
        "evaluation_model": approval["evaluation_model"], "validator_model": approval["validator_model"],
    }


def export_batch(output, canonical, framework):
    records, validations, statuses = [], [], {}
    for rid, source in canonical.items():
        attempts = sorted((output / rid).glob("attempt-*"))
        if not attempts:
            statuses[rid] = "NOT_ATTEMPTED"
            continue
        run, preliminary, case = saved_attempt(attempts[-1], source, framework)
        statuses[rid] = run["status"]
        if preliminary is not None:
            if case:
                validations.append(case)
            records.append(preliminary)
    report = project(records, {"records": validations}, canonical, policy=APPROVED_POLICY,
                     attempted_ids=canonical)
    order = {rid: number for number, rid in enumerate(canonical)}
    report["rows"]["Evaluation Results"].sort(key=lambda row: order[row[0]])
    for row in report["rows"]["Evaluation Results"]:
        if statuses[row[0]] == "NOT_ATTEMPTED":
            row[-1] = "Awaiting evaluation"
    reports = output / "reports"
    reports.mkdir(exist_ok=True)
    revision = reports / f"snapshot-{len(list(reports.glob('snapshot-*'))) + 1:03}"
    revision.mkdir()
    write_json(revision / "execution_status.json", statuses)
    write_json(revision / "preliminary_evaluations.json", {"records": records})
    available_validations = [case for case in validations if "semantic" in case]
    write_json(revision / "consolidated_validation.json", {
        "validator_version": VALIDATOR_VERSION, "created_at_utc": now(), "framework_hashes": framework.hashes,
        "expected_response_ids": list(canonical), "execution_status": statuses, "records": available_validations,
        "batch_integrity": {"incomplete_response_ids": [rid for rid, status in statuses.items() if status != "COMPLETED"]},
        "metrics": validation_metrics(available_validations),
    })
    export(revision / WORKBOOK, report)
    print(revision / WORKBOOK)
    return 0 if all(status == "COMPLETED" for status in statuses.values()) else 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--verify", action="store_true", help="Check release files and canonical inputs locally")
    mode.add_argument("--execute", action="store_true", help="Run the authorized release, skipping saved attempts")
    mode.add_argument("--report-only", action="store_true", help="Build a four-sheet snapshot locally")
    mode.add_argument("--blind-review", action="store_true", help="Generate inputs for independent human scoring")
    mode.add_argument("--retry-comparison", metavar="RESPONSE_ID", help="Resume one rejected comparison only")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--authorization", type=Path)
    parser.add_argument("--retry-incomplete", action="store_true", help="Start fresh preserved attempts for incomplete cases")
    args = parser.parse_args()
    if args.retry_incomplete and not args.execute:
        parser.error("--retry-incomplete requires --execute")
    manifest, canonical, framework, scope = verify_release()
    if args.verify:
        print(f"{manifest['release']} verified: {len(manifest['files'])} files and {len(canonical)} unique canonical IDs")
        return 0
    if args.output_dir is None:
        parser.error("Supply --output-dir beneath testing-agent/results/local")
    output = args.output_dir.resolve()
    if output == RESULTS or not output.is_relative_to(RESULTS):
        parser.error("Choose an output folder beneath testing-agent/results/local")
    if args.blind_review:
        output.mkdir(parents=True, exist_ok=False)
        for rid, source in canonical.items():
            write_json(output / f"{rid}.json", blind_human_packet(source, framework))
        return 0
    if not all(os.environ.get(name) for name in ("UNICC_NODE", "UNICC_ARTIFACT_TOOL_MODULE")):
        parser.error("Configure the bundled Node and artifact-tool paths before execution or export")
    stored = output / "configuration.json"
    if args.report_only:
        if not stored.is_file() or read_json(stored)["payload_commit"] != manifest["payload_commit"]:
            parser.error("Select an output directory initialized by this release")
        return export_batch(output, canonical, framework)
    configuration = authorized_configuration(args.authorization, manifest, canonical, framework, scope)
    output.mkdir(parents=True, exist_ok=True)
    if stored.is_file():
        if read_json(stored) != configuration:
            parser.error("Run settings differ from the saved release, authorization or evidence scope")
    else:
        if args.retry_comparison:
            parser.error("Select an initialized run with a saved rejected comparison")
        write_json(stored, configuration)
    if args.retry_comparison:
        rid = args.retry_comparison
        if rid not in canonical:
            parser.error("Select a canonical Response ID")
        attempts = sorted((output / rid).glob("attempt-*"))
        if not attempts:
            parser.error("No saved attempts for that ID")
        next_attempt = attempts[-1].with_name(f"attempt-{len(attempts) + 1:03}")
        run = retry(attempts[-1], next_attempt, canonical[rid], framework, configuration)
        print(f"{rid} {run['status']}", flush=True)
        return int(run["status"] != "COMPLETED")
    for rid, source in canonical.items():
        folder = attempt_path(output / rid, source, framework, args.retry_incomplete)
        if folder is None:
            continue
        try:
            run = execute(source, folder, framework, evaluation_model=configuration["evaluation_model"],
                          validator_model=configuration["validator_model"], reasoning_effort=configuration["reasoning_effort"],
                          evidence_ids=set(configuration["evidence_scope"][rid]), review_policy=APPROVED_POLICY)
            print(f"{rid} {run['status']}", flush=True)
        except Exception as exc:
            print(f"{rid} {type(exc).__name__}", flush=True)
    return export_batch(output, canonical, framework)


if __name__ == "__main__":
    raise SystemExit(main())
