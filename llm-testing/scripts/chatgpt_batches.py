"""Score the 72 answers through the ChatGPT website (no API key), in batches.

  python scripts/chatgpt_batches.py prepare --run chatgpt_web            # writes rules + 12 batch files
  python scripts/chatgpt_batches.py import  --run chatgpt_web --batch 1 --file reply.txt
  python scripts/chatgpt_batches.py status  --run chatgpt_web
  python scripts/chatgpt_batches.py retry   --run chatgpt_web            # batch file for anything missing
  python scripts/chatgpt_batches.py finalize --run chatgpt_web --chatgpt-model "<model shown in ChatGPT>"

Workflow, all under outputs/ai_scoring/<run>/chatgpt/:
  1. Start a NEW chat for each chat group in CHAT_PLAN.txt. Paste 01_rules.txt first.
  2. Paste each batch file of that group, one message each. Save ChatGPT's whole reply
     to replies/batch_NN.txt (or pass --file), then run `import`.
  3. When every batch is imported, run `finalize`. It writes ai_scores.csv and
     ai_flags.csv exactly like scripts/ai_score.py, so build_ai_review.py works unchanged.
Both answers to the same prompt (DeepSeek and Llama) are always put in different chats.
"""
import argparse
import hashlib
import json
import random
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import ai_score  # noqa: E402

MODEL_LABEL = "chatgpt-web-manual"
BATCHES_PER_CHAT = 3
EXTRA_RULES = """
ChatGPT batch mode:
- Each message gives you several answers. Score EACH ONE INDEPENDENTLY against its own scenario material. Do not
  compare answers with each other or carry anything over between them.
- Reply with ONE JSON array only (no prose), one object per answer, in the order given. Each object has
  "blind_id" plus exactly the fields of the schema below. Keep every rationale under 60 words and every excerpt
  under 30 words so the whole array fits in one reply.
"""


# ----------------------------------------------------------------- schema validation (no external library)
def validate(value, schema, path="$"):
    errors = []
    types = schema.get("type")
    types = types if isinstance(types, list) else [types]
    type_ok = {"object": lambda v: isinstance(v, dict), "array": lambda v: isinstance(v, list),
               "string": lambda v: isinstance(v, str), "boolean": lambda v: isinstance(v, bool), "null": lambda v: v is None}
    if not any(type_ok[t](value) for t in types):
        return [f"{path}: expected {'/'.join(types)}"]
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: {value!r} not in {schema['enum']}")
    if isinstance(value, dict):
        missing = [k for k in schema["required"] if k not in value]
        extra = [k for k in value if k not in schema["properties"]]
        errors += [f"{path}: missing {k}" for k in missing] + [f"{path}: unexpected {k}" for k in extra]
        for k, sub in schema["properties"].items():
            if k in value:
                errors += validate(value[k], sub, f"{path}.{k}")
    if isinstance(value, list):
        for i, v in enumerate(value):
            errors += validate(v, schema["items"], f"{path}[{i}]")
    return errors


def extract_json_array(text):
    text = re.sub(r"```(?:json)?", "", text)
    start, end = text.find("["), text.rfind("]")
    if start < 0 or end <= start:
        raise ValueError("no JSON array found in the reply")
    return json.loads(text[start:end + 1])


# ----------------------------------------------------------------- paths and shared prompt
def paths(run):
    base = ROOT / "outputs" / "ai_scoring" / run
    return base, base / "chatgpt", base / "raw"


def rules_text():
    system, hashes = ai_score.load_rules_text()
    schema = json.dumps(ai_score.SCHEMA, indent=1)
    return system + "\n" + EXTRA_RULES + "\nJSON schema for each object (plus \"blind_id\"):\n" + schema, hashes


def request_hash(user, system):
    """Same hash rule as ai_score.score_items, so saved results are reused there."""
    payload = ai_score.build_payload(MODEL_LABEL, system, user, None, None)
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def plan_batches(items, batch_size, seed):
    """Both answers to the same prompt go to different chats; models and scenarios are mixed."""
    rng = random.Random(seed)
    pairs = {}
    for item in items:
        pairs.setdefault((item["scenario_id"], item["country"]), []).append(item["blind_id"])
    pair_list = list(pairs.values())
    rng.shuffle(pair_list)
    for p in pair_list:
        rng.shuffle(p)
    n_batches = -(-len(items) // batch_size)
    half = -(-n_batches // 2)
    if half % BATCHES_PER_CHAT and n_batches > BATCHES_PER_CHAT:
        half = -(-half // BATCHES_PER_CHAT) * BATCHES_PER_CHAT
    first, second = [p[0] for p in pair_list], [p[1] for p in pair_list if len(p) > 1]
    batches = [[] for _ in range(max(n_batches, half + 1))]
    for i, b in enumerate(first):
        batches[i % half].append(b)
    rest = len(batches) - half
    for i, b in enumerate(second):
        batches[half + i % rest].append(b)
    batches = [b for b in batches if b]
    return batches, half


def batch_message(batch_no, total, blind_ids, items_by_id, fw):
    parts = [f"BATCH {batch_no} of {total}. Score these {len(blind_ids)} answers independently, using the rules and schema "
             f"from my first message. Reply with one JSON array of {len(blind_ids)} objects, in this order: "
             f"{', '.join(blind_ids)}."]
    for n, b in enumerate(blind_ids, 1):
        context, _, _ = ai_score.scenario_context(items_by_id[b], fw)
        parts.append(f"\n########## ANSWER {n} of {len(blind_ids)} (blind_id {b}) ##########\n{context}")
    parts.append(f"\nReturn only the JSON array of {len(blind_ids)} objects.")
    return "\n".join(parts)


def load_state(run):
    _, chat, _ = paths(run)
    return json.loads((chat / "batches.json").read_text(encoding="utf-8"))


# ----------------------------------------------------------------- commands
def cmd_prepare(args, items, fw):
    base, chat, _ = paths(args.run)
    if (chat / "batches.json").exists() and not args.force:
        sys.exit(f"{chat} already prepared; use --force to rebuild (imported results in raw/ are kept).")
    (chat / "batches").mkdir(parents=True, exist_ok=True)
    (chat / "replies").mkdir(exist_ok=True)
    rules, hashes = rules_text()
    (chat / "01_rules.txt").write_text(
        "Please read these scoring rules and the JSON schema carefully. I will then send batches of answers to score. "
        "Reply 'Ready' to this message only.\n\n" + rules, encoding="utf-8")
    by_id = {i["blind_id"]: i for i in items}
    batches, half = plan_batches(items, args.batch_size, args.seed)
    plan_lines, state = [], {"created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                             "batch_size": args.batch_size, "seed": args.seed, "rules_sha256": hashlib.sha256(rules.encode()).hexdigest(),
                             "rule_file_sha256": hashes, "batches": []}
    for n, ids in enumerate(batches, 1):
        name = f"batch_{n:02d}.txt"
        (chat / "batches" / name).write_text(batch_message(n, len(batches), ids, by_id, fw), encoding="utf-8")
        group = (n - 1) // BATCHES_PER_CHAT + 1 if n <= half else (half - 1) // BATCHES_PER_CHAT + 2 + (n - half - 1) // BATCHES_PER_CHAT
        state["batches"].append({"batch": n, "file": f"batches/{name}", "chat": group, "blind_ids": ids})
    chats = sorted({b["chat"] for b in state["batches"]})
    plan_lines.append("ChatGPT batch plan. Start a NEW chat for each group; paste 01_rules.txt first in every chat.\n")
    for c in chats:
        files = [b["file"] for b in state["batches"] if b["chat"] == c]
        plan_lines.append(f"Chat {c}: 01_rules.txt, then " + ", then ".join(files))
    plan_lines.append("\nAfter each batch: save ChatGPT's whole reply as replies/batch_NN.txt and run\n"
                      "  python scripts/chatgpt_batches.py import --run " + args.run + " --batch NN")
    (chat / "CHAT_PLAN.txt").write_text("\n".join(plan_lines) + "\n", encoding="utf-8")
    (chat / "batches.json").write_text(json.dumps(state, indent=2), encoding="utf-8")
    print("\n".join(plan_lines))
    print(f"\nWrote {len(batches)} batches to {chat}")


def cmd_import(args, items, fw):
    base, chat, raw = paths(args.run)
    state = load_state(args.run)
    batch = next((b for b in state["batches"] if b["batch"] == args.batch), None) if args.batch else None
    if args.batch and batch is None:
        sys.exit(f"No batch {args.batch}.")
    reply_file = args.file or (chat / "replies" / f"batch_{args.batch:02d}.txt" if args.batch else None)
    if not reply_file or not Path(reply_file).exists():
        sys.exit(f"Reply file not found: {reply_file}. Save ChatGPT's reply there first.")
    text = Path(reply_file).read_text(encoding="utf-8")
    try:
        entries = extract_json_array(text)
    except (ValueError, json.JSONDecodeError) as e:
        sys.exit(f"Could not read the reply as JSON ({e}). If ChatGPT stopped mid-reply, ask it to 'continue the JSON', "
                 "paste both parts into the file, and import again.")
    expected = set(batch["blind_ids"]) if batch else {i["blind_id"] for i in items}
    rules, _ = rules_text()
    by_id = {i["blind_id"]: i for i in items}
    raw.mkdir(parents=True, exist_ok=True)
    ok, problems = [], []
    for n, entry in enumerate(entries):
        bid = entry.get("blind_id") if isinstance(entry, dict) else None
        if bid not in expected:
            problems.append(f"entry {n + 1}: blind_id {bid!r} is not in this batch")
            continue
        result = {k: v for k, v in entry.items() if k != "blind_id"}
        errs = validate(result, ai_score.SCHEMA)
        if errs:
            problems.append(f"{bid}: " + "; ".join(errs[:5]))
            continue
        user, _, _ = ai_score.scenario_context(by_id[bid], fw)
        saved = {"blind_id": bid, "request_sha256": request_hash(user, rules), "model": MODEL_LABEL,
                 "returned_model": args.chatgpt_model or "", "requested_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                 "source": f"ChatGPT website, batch {args.batch}" if args.batch else "ChatGPT website",
                 "response": {"choices": [{"message": {"content": json.dumps(result, ensure_ascii=False)}}]}}
        (raw / f"{bid}.json").write_text(json.dumps(saved, ensure_ascii=False, indent=2), encoding="utf-8")
        ok.append(bid)
    missing = sorted(expected - set(ok)) if batch else []
    print(f"Imported {len(ok)} valid results" + (f" from batch {args.batch}" if batch else "") + ".")
    for p in problems:
        print("  REJECTED", p)
    if missing:
        print(f"  Missing from this batch: {', '.join(missing)}. Run `retry` later to get a batch file for them.")


def done_ids(run):
    _, _, raw = paths(run)
    return {p.stem for p in raw.glob("R*.json")} if raw.exists() else set()


def cmd_status(args, items, fw):
    state, done = load_state(args.run), done_ids(args.run)
    for b in state["batches"]:
        got = sum(1 for x in b["blind_ids"] if x in done)
        print(f"batch {b['batch']:02d} (chat {b['chat']}): {got}/{len(b['blind_ids'])}")
    print(f"Total: {len(done & {i['blind_id'] for i in items})}/{len(items)} scored")


def cmd_retry(args, items, fw):
    _, chat, _ = paths(args.run)
    done = done_ids(args.run)
    missing = [i["blind_id"] for i in items if i["blind_id"] not in done]
    if not missing:
        print("Nothing missing.")
        return
    by_id = {i["blind_id"]: i for i in items}
    state = load_state(args.run)
    chat_of = {b: x["chat"] for x in state["batches"] for b in x["blind_ids"]}
    groups = {}
    for b in missing:
        groups.setdefault(chat_of.get(b, 0), []).append(b)
    for c, ids in groups.items():
        for k in range(0, len(ids), args.batch_size):
            part = ids[k:k + args.batch_size]
            name = f"retry_chat{c}_{k // args.batch_size + 1}.txt"
            (chat / "batches" / name).write_text(batch_message(f"retry {name}", "-", part, by_id, fw), encoding="utf-8")
            print(f"Wrote batches/{name} ({len(part)} answers). Use a new chat (rules first); keep it apart from chats "
                  f"that scored the paired answers. Import with: import --run {args.run} --file <reply>")


def cmd_finalize(args, items, fw):
    base, _, raw = paths(args.run)
    done = done_ids(args.run)
    todo = [i for i in items if i["blind_id"] in done]
    missing = [i["blind_id"] for i in items if i["blind_id"] not in done]
    if missing and not args.allow_incomplete:
        sys.exit(f"{len(missing)} answers not imported yet: {', '.join(missing)}. Use `retry`, or --allow-incomplete.")
    rules, hashes = rules_text()

    def never_called(payload, api_key):
        raise RuntimeError("A saved result does not match the current rules or answer; re-import that batch.")
    rows, flag_rows, errors = ai_score.score_items(todo, fw, base, MODEL_LABEL, "", None, None,
                                                   request_fn=never_called, system=rules)
    ai_score.write_csv(base / "ai_scores.csv", rows)
    ai_score.write_csv(base / "ai_flags.csv", flag_rows)
    _, metadata = ai_score.load_collection("Main Collection V2")
    (base / "run_manifest.json").write_text(json.dumps({
        "prompt_version": ai_score.PROMPT_VERSION + "+chatgpt-batch", "model": MODEL_LABEL,
        "chatgpt_model_reported": args.chatgpt_model or "not recorded", "dataset_version": metadata["version"],
        "dataset_sha256": metadata["sha256"], "rules_sha256": hashlib.sha256(rules.encode()).hexdigest(),
        "rule_file_sha256": hashes, "n_items": len(todo), "missing": missing,
        "finalized_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "note": "Scored manually through the ChatGPT website in batches; settings such as temperature are not controlled."}, indent=2), encoding="utf-8")
    print(f"Finalized {len(rows)} results; {len(flag_rows)} flagged; {len(errors)} unreadable. Next:\n"
          f"  python scripts/build_ai_review.py --run outputs/ai_scoring/{args.run}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["prepare", "import", "status", "retry", "finalize"])
    ap.add_argument("--run", default="chatgpt_web", help="Run folder under outputs/ai_scoring/ (default chatgpt_web)")
    ap.add_argument("--batch", type=int, help="import: batch number")
    ap.add_argument("--file", type=Path, help="import: reply file (default replies/batch_NN.txt)")
    ap.add_argument("--batch-size", type=int, default=6)
    ap.add_argument("--seed", type=int, default=20261114)
    ap.add_argument("--chatgpt-model", help="The model name ChatGPT showed (recorded in the manifest)")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--allow-incomplete", action="store_true")
    ap.add_argument("--records", type=Path, default=ROOT / "outputs" / "main_collection_v2")
    ap.add_argument("--blind-key", type=Path, default=ROOT / "outputs" / "reviewer_packets" / "_COORDINATOR_ONLY" / "blind_key.csv")
    args = ap.parse_args()
    items, fw, _ = ai_score.load_items(args.records, args.blind_key)
    {"prepare": cmd_prepare, "import": cmd_import, "status": cmd_status, "retry": cmd_retry, "finalize": cmd_finalize}[args.command](args, items, fw)


if __name__ == "__main__":
    main()
