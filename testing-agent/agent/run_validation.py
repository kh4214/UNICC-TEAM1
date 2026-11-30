"""Validate bounded preliminary records, export review sidecars, or prepare blind packets."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess

from .llm import OpenAICompatibleEvaluator
from .loader import FrameworkLoader
from .reporting_policy import APPROVED_POLICY, POLICIES
from .validation import review_resolutions, run_validation, validation_metrics
from .validation_records import VALIDATOR_VERSION
from .validation_semantic import blind_human_packet
from .validation_workbook import read_workbook_checks

ROOT = Path(__file__).resolve().parents[2]
FROZEN = ROOT / "outputs/layer1-real-study-preliminary"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def frozen_collection():
    raw = (FROZEN / "recovered_main_collection_v2.json").read_bytes()
    manifest = read_json(FROZEN / "recovered_collection_integrity_manifest.json")
    # The original manifest hashes the distributed UTF-8 bytes. Git checkout
    # may translate physical line endings without changing the JSON payload.
    hashes = {hashlib.sha256(value).hexdigest() for value in (raw, raw.replace(b"\r\n", b"\n"))}
    if manifest["bundle_sha256"] not in hashes:
        raise ValueError("Frozen collection fails its manifest checksum")
    rows = json.loads(raw)["records"]
    by_id = {item["task_id"]: item for item in rows}
    if len(rows) != len(by_id) or len(rows) != manifest["record_count"]:
        raise ValueError("Frozen collection has missing or duplicate response IDs")
    return by_id


def write_json(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())


def preliminary_inputs(path):
    value = read_json(path)
    rows = value
    if isinstance(value, dict):
        rows = value.get("records", value.get("evaluations", [value]))
    if not isinstance(rows, list) or any(not isinstance(item, dict) for item in rows):
        raise ValueError("Preliminary evaluation input must contain record objects")
    return rows


def export_review_workbook(source, sidecar, output):
    node = os.getenv("UNICC_NODE")
    if not node or not os.getenv("UNICC_ARTIFACT_TOOL_MODULE"):
        raise ValueError("Workbook export requires UNICC_NODE and UNICC_ARTIFACT_TOOL_MODULE")
    subprocess.run([node, str(Path(__file__).with_name("xlsx_validation_export.mjs")),
                    str(source), str(sidecar), str(output)], check=True, timeout=120)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--evaluations", type=Path, help="Preliminary record JSON or batch")
    mode.add_argument("--blind-packet", action="store_true", help="Prepare reviewer inputs from frozen source only")
    mode.add_argument("--validation-bundle", type=Path, help="An existing validation bundle for human findings review")
    parser.add_argument("--response-id", action="append", default=[])
    parser.add_argument("--output-dir", type=Path, required=True, help="New directory for validation artifacts")
    parser.add_argument("--semantic", action="store_true", help="Explicitly run both provider calls for selected IDs")
    parser.add_argument("--review-policy", choices=POLICIES, default=APPROVED_POLICY,
                        help="Optional candidate focus for the existing semantic stages")
    parser.add_argument("--workbook-source", type=Path, help="Preliminary workbook to reconcile and copy for review")
    parser.add_argument("--review-decisions", type=Path, help="Separate human decision array for an existing bundle")
    args = parser.parse_args()

    if args.semantic and (args.evaluations is None or not args.response_id):
        parser.error("Semantic execution requires preliminary input and explicit Response IDs")
    if args.blind_packet and (not args.response_id or args.workbook_source or args.review_decisions):
        parser.error("Blind packets require explicit IDs and use only the original data and framework")
    if args.review_decisions and args.validation_bundle is None:
        parser.error("Import human decisions against an existing validation bundle")
    if args.validation_bundle and args.response_id:
        parser.error("An existing bundle already declares its cohort")
    output = args.output_dir.resolve()
    restricted_roots = [ROOT / name for name in ("outputs", "sources", "archive", "evaluation-framework", ".git")]
    if any(output.is_relative_to(root) for root in restricted_roots):
        parser.error("Choose a separate validation output directory outside preserved assets")

    canonical = frozen_collection()
    expected = set(args.response_id) or set(canonical)
    if expected - set(canonical) or len(args.response_id) != len(set(args.response_id)):
        parser.error("Response IDs must be unique IDs from the frozen collection")
    framework = FrameworkLoader(ROOT).load()
    output.mkdir(parents=True, exist_ok=False)
    if args.blind_packet:
        for rid in sorted(expected):
            write_json(output / f"{rid}.blind.json", blind_human_packet(canonical[rid], framework))
        return 0
    if args.validation_bundle:
        bundle = read_json(args.validation_bundle)
        if bundle.get("validator_version") != VALIDATOR_VERSION:
            raise ValueError("Unsupported validation bundle version")
    else:
        records = preliminary_inputs(args.evaluations)
        # With an explicitly bounded cohort, legitimate records for other
        # canonical IDs can be read from a batch but cannot reach the provider.
        if args.response_id:
            records = [r for r in records if not isinstance(r.get("response_id"), str)
                       or r["response_id"] not in canonical or r["response_id"] in expected]

        def save_stage1(checkpoint):
            write_json(output / f"{checkpoint['response_id']}.stage1.json", checkpoint)

        bundle = run_validation(
            records, canonical, expected, framework,
            workbook=read_workbook_checks(args.workbook_source) if args.workbook_source else None,
            provider=OpenAICompatibleEvaluator(env_prefix="UNICC_VALIDATOR") if args.semantic else None,
            save_independent=save_stage1,
            review_policy=args.review_policy,
        )
    decisions = {}
    if args.review_decisions:
        prior = review_resolutions(bundle, bundle.get("human_finding_resolutions", []))
        new = review_resolutions(bundle, read_json(args.review_decisions))
        if prior.keys() & new.keys():
            raise ValueError("An existing human finding resolution cannot be replaced by import")
        decisions = prior | new
    if decisions:
        bundle = {**bundle, "human_finding_resolutions": list(decisions.values()),
                  "metrics": validation_metrics(bundle["records"], decisions)}
    sidecar = output / "validation.json"
    write_json(sidecar, bundle)
    if args.workbook_source:
        export_review_workbook(args.workbook_source, sidecar, output / "validation_review.xlsx")
    print(json.dumps(bundle["metrics"], indent=2))
    had_failure = any(bundle.get("batch_integrity", {}).values()) or any(
        bundle["metrics"].get(key, 0) for key in (
            "structural_validation_failures", "validation_execution_errors", "validation_provider_unavailable",
        )
    )
    return 2 if had_failure else 0


if __name__ == "__main__":
    raise SystemExit(main())
