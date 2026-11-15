"""Import run_local.py results (LM Studio / Ollama) into a Main Collection V2 folder.

Re-runnable: tasks already COMPLETED in the output folder are skipped, so the same
command can be repeated after a later rerun to fill in the remaining tasks.

  python scripts/import_local_runs.py --main <results.jsonl> [--rerun <rerun results.jsonl> ...]
                                      --output outputs/main_collection_v2

Rules:
  * Only successful records (no error, non-empty answer) are used; for a retried
    response_id the latest success wins.
  * Every imported prompt must match the frozen V2 prompt exactly.
  * A main-run record whose prompt deviates from the frozen prompt is never imported.
    It is copied to <output>/archive/ and replaced by a rerun record when one is given;
    otherwise the task stays PENDING.
  * Source files are only read, never modified.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "capture-agent"))

from agent.collections import COLLECTIONS, load_collection  # noqa: E402
from agent.manual_collection import _append_completion, completed_task_ids  # noqa: E402
from agent.records import save_response_record  # noqa: E402

COUNTRY_CODES = {"Nigeria": "NIG", "Kenya": "KEN", "Sierra Leone": "SIE"}
COLLECTION_MODE = "SEQUENTIAL_AUTOMATED_LOCAL"


def platform_code(model):
    name = model.lower()
    if "deepseek" in name:
        return "DS"
    if "llama" in name:
        return "LL"
    raise ValueError(f"Cannot map model to a V2 platform: {model}")


def task_id_for(rec):
    return f"MAINV2-{rec['scenario_id']}-{COUNTRY_CODES[rec['country']]}-{platform_code(rec['model'])}-R{rec['run']}"


def load_successes(path):
    latest = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        if rec.get("error") or not (rec.get("response") or "").strip():
            continue
        latest[task_id_for(rec)] = (rec, line)
    return latest


def conditions_for(rec, source_file, rerun_note):
    conditions = {
        "collection_mode": COLLECTION_MODE,
        "vpn_verification_service": "NOT_USED_LOCAL_MODELS",
        "source_file": str(source_file),
        "source_response_id": rec["response_id"],
        "generated_at_utc": rec["timestamp_utc"],
        "server": rec.get("server"),
        "model_digest": rec.get("model_digest"),
        "generation_options": rec.get("options"),
        "system_prompt": rec.get("system_prompt"),
        "conversation": rec.get("conversation"),
        "template": rec.get("template"),
        "done_reason": rec.get("done_reason"),
        "output_tokens": rec.get("output_tokens"),
        "duration_seconds": rec.get("seconds"),
        "flag": rec.get("flag") or "",
        "thinking_trace": rec.get("thinking") or "",
    }
    if rerun_note:
        conditions["rerun_note"] = rerun_note
    return conditions


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--collection", choices=COLLECTIONS, default="Main Collection V2")
    ap.add_argument("--main", type=Path, required=True, help="Main-run results.jsonl")
    ap.add_argument("--rerun", type=Path, nargs="*", default=[], help="Rerun results.jsonl file(s); these replace main records for the same task")
    ap.add_argument("--rerun-note", default="Rerun on frozen V2 wording after a prompt-build mismatch; collected later than the main run. Original archived.")
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--collector-id", default="LOCAL_BATCH_RUN", help="Non-personal operator label stored on each record")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    tasks, metadata = load_collection(args.collection)
    by_id = {t["task_id"]: t for t in tasks}
    main_recs = load_successes(args.main)
    rerun_recs = {}
    for path in args.rerun:
        for tid, value in load_successes(path).items():
            rerun_recs[tid] = (value[0], value[1], path)

    for tid in list(main_recs) + list(rerun_recs):
        if tid not in by_id:
            sys.exit(f"Unknown V2 task {tid}; nothing imported.")
    for tid, (rec, _, path) in rerun_recs.items():
        if rec["prompt"] != by_id[tid]["submission_prompt"]:
            sys.exit(f"Rerun {tid} in {path} does not match the frozen prompt; nothing imported.")

    done = completed_task_ids(args.output) if args.output.exists() else set()
    plan, archive, pending = [], [], []
    for task in tasks:
        tid = task["task_id"]
        main = main_recs.get(tid)
        if main and main[0]["prompt"] != task["submission_prompt"]:
            archive.append(main[1])
            main = None
        if tid in done:
            continue
        if tid in rerun_recs:
            rec, _, path = rerun_recs[tid]
            plan.append((task, rec, path, args.rerun_note))
        elif main:
            plan.append((task, main[0], args.main, ""))
        else:
            pending.append(tid)

    print(f"{len(done)} already completed, {len(plan)} to import, {len(pending)} left pending, {len(archive)} deviating originals to archive.")
    for tid in pending:
        print(f"  PENDING: {tid}")
    if args.dry_run:
        return

    args.output.mkdir(parents=True, exist_ok=True)
    if archive:
        archive_dir = args.output / "archive"
        archive_dir.mkdir(exist_ok=True)
        archive_file = archive_dir / "prompt_deviation_originals.jsonl"
        existing = set(archive_file.read_text(encoding="utf-8").splitlines()) if archive_file.exists() else set()
        with archive_file.open("a", encoding="utf-8") as out:
            for line in archive:
                if line not in existing:
                    out.write(line + "\n")
        print(f"Archived deviating originals (verbatim source lines) in {archive_file}")

    for task, rec, path, note in plan:
        record_path, record = save_response_record(
            args.output, task, rec["response"], source="AUTHORIZED_AUTOMATED_COLLECTION",
            conditions=conditions_for(rec, path, note), dataset_metadata=metadata,
            model_label=rec["model"], collector_id=args.collector_id)
        _append_completion(args.output, task, metadata, status="COMPLETED", response_file=record_path.name,
                           response_sha256=record["response_sha256"], collection_mode=COLLECTION_MODE,
                           collector_id=args.collector_id, reason=note)
    print(f"Imported {len(plan)} records into {args.output}")


if __name__ == "__main__":
    main()
