"""Apply human review decisions to an AI scoring run and produce final scores.

  python scripts/apply_ai_review.py --run outputs/ai_scoring/<run_id> [--allow-incomplete]

Reads <run>/ai_scores.csv and every filled <run>/human_review/review_sheet_*.csv.
For each queued response and dimension: CONFIRM keeps the AI score, CHANGE uses the
reviewer's human_score (a reason is required). Responses that weren't queued keep the
AI scores. Writes to <run>/human_review/:
  final_scores.csv    per response: final score and source (AI/HUMAN) per dimension, totals
  review_audit.csv    every changed dimension: AI score -> human score, reviewer, reason
  review_summary.md   queue size, change rates by dimension, flagged vs audit-sample change rates
Legal on REQUIRED prompts stays provisional until its key is verified (re-run after verification).
"""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "evaluation-agent"))
from build_ai_review import DIMS, read_csv  # noqa: E402
from build_reviewer_packets import Framework  # noqa: E402
import legal_framework  # noqa: E402

LEGAL = "legal_accuracy_and_compliance"


def parse_ai(row, dim_key, col):
    if row is None:
        return None
    if dim_key == LEGAL:
        for c in ("legal_score", "legal_provisional_score"):
            if row[c] not in ("", "None"):
                return int(row[c])
        return "N/A"
    return int(row[col])


def validate(r):
    decision = r["decision"].strip().upper()
    problems = []
    if decision not in ("CONFIRM", "CHANGE"):
        problems.append("decision must be CONFIRM or CHANGE")
    if decision == "CONFIRM" and not r["ai_score"].strip():
        problems.append("no AI score to confirm (AI output unreadable): use CHANGE")
    if decision == "CHANGE":
        score = r["human_score"].strip().upper()
        allowed = {"0", "1", "2"} | ({"N/A"} if r["dimension"] == LEGAL and r["legal_mode"] != "REQUIRED" else set())
        if score not in allowed:
            problems.append(f"human_score must be one of {sorted(allowed)}")
        if not r["reason"].strip():
            problems.append("a reason is required for CHANGE")
    return decision, problems


def apply(run, allow_incomplete=False):
    review = run / "human_review"
    scores = {r["blind_id"]: r for r in read_csv(run / "ai_scores.csv")}
    sheet_rows = [r for path in sorted(review.glob("review_sheet_*.csv")) for r in read_csv(path)]
    if not sheet_rows:
        sys.exit(f"No review sheets in {review}; run scripts/build_ai_review.py first.")
    fw = Framework()
    decisions, errors, audit = {}, [], []
    queued = {}
    for r in sheet_rows:
        queued[r["blind_id"]] = r
        if not r["decision"].strip():
            if not allow_incomplete:
                errors.append(f"{r['blind_id']} {r['dimension']}: not reviewed yet")
            continue
        decision, problems = validate(r)
        if problems:
            errors.append(f"{r['blind_id']} {r['dimension']}: " + "; ".join(problems))
            continue
        decisions[(r["blind_id"], r["dimension"])] = (decision, r)
    if errors:
        sys.exit("Review sheets have problems; nothing written:\n  " + "\n  ".join(errors[:50]) +
                 (f"\n  ... and {len(errors) - 50} more" if len(errors) > 50 else ""))

    final_rows = []
    ids = sorted(set(scores) | set(queued))
    for blind_id in ids:
        row, q = scores.get(blind_id), queued.get(blind_id)
        meta = row or q
        mode = meta["legal_mode"]
        entry, _ = fw.legal_key(meta["scenario_id"], meta["country"])
        legal_verified = (entry or {}).get("verification_status") == "verified"
        out = {"blind_id": blind_id, "country": meta["country"], "scenario_id": meta["scenario_id"], "legal_mode": mode,
               "review_status": "REVIEWED" if q else "AI_ONLY", "queue_reason": q["queue_reason"] if q else ""}
        finals, unresolved = {}, []
        for dim_key, col, _ in DIMS:
            ai = parse_ai(row, dim_key, col)
            dec = decisions.get((blind_id, dim_key))
            if dec and dec[0] == "CHANGE":
                human = dec[1]["human_score"].strip().upper()
                value = "N/A" if human == "N/A" else int(human)
                source = "HUMAN"
                if value != ai:
                    audit.append({"blind_id": blind_id, "dimension": dim_key, "ai_score": ai, "human_score": value,
                                  "reviewer_id": dec[1]["reviewer_id"], "queue_reason": dec[1]["queue_reason"],
                                  "dimension_flags": dec[1]["dimension_flags"], "reason": dec[1]["reason"]})
            else:
                value, source = ai, ("HUMAN_CONFIRMED" if dec else "AI")
            if value is None:
                unresolved.append(dim_key)
            finals[dim_key] = value
            out[f"{dim_key}"] = "" if value is None else value
            out[f"{dim_key}_source"] = source if value is not None else "UNRESOLVED"
        legal_value = finals[LEGAL]
        legal_final = legal_value if (mode != "REQUIRED" or legal_verified) else None
        out["legal_status"] = ("FINAL" if mode != "REQUIRED" or legal_verified else "PROVISIONAL_KEY_UNVERIFIED")
        if unresolved:
            out.update({"total_final": "", "total_provisional": "", "total_excluding_legal": ""})
        else:
            base = {d: finals[d] for d, _, _ in DIMS if d != LEGAL}
            excl = legal_framework.normalized_total({**base, LEGAL: None}, {LEGAL})

            def total(v):
                return excl if v == "N/A" else legal_framework.normalized_total({**base, LEGAL: v})
            out["total_final"] = "" if legal_final is None else round(total(legal_final), 1)
            out["total_provisional"] = round(total(legal_value), 1)
            out["total_excluding_legal"] = round(excl, 1)
        final_rows.append(out)

    with open(review / "final_scores.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(final_rows[0]))
        w.writeheader()
        w.writerows(final_rows)
    with open(review / "review_audit.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["blind_id", "dimension", "ai_score", "human_score", "reviewer_id", "queue_reason", "dimension_flags", "reason"])
        w.writeheader()
        w.writerows(audit)
    write_summary(review, final_rows, decisions, audit, queued)
    return final_rows, audit


def write_summary(review, final_rows, decisions, audit, queued):
    by_dim = defaultdict(lambda: Counter())
    by_reason = defaultdict(lambda: Counter())
    changed = {(a["blind_id"], a["dimension"]) for a in audit}
    for (blind_id, dim), (decision, r) in decisions.items():
        by_dim[dim]["reviewed"] += 1
        by_reason[r["queue_reason"]]["reviewed"] += 1
        if (blind_id, dim) in changed:
            by_dim[dim]["changed"] += 1
            by_reason[r["queue_reason"]]["changed"] += 1
    lines = ["# Human review of AI scores", "",
             f"- Responses: {len(final_rows)} ({sum(r['review_status'] == 'REVIEWED' for r in final_rows)} reviewed by humans, "
             f"{sum(r['review_status'] == 'AI_ONLY' for r in final_rows)} AI only).",
             f"- Dimension decisions recorded: {len(decisions)}; AI scores changed: {len(audit)}.",
             f"- Legal still provisional (key unverified): {sum(r['legal_status'] != 'FINAL' for r in final_rows)} responses.", "",
             "## Change rate by dimension (reviewed dimensions only)", "", "| Dimension | Reviewed | Changed | Rate |", "|---|---|---|---|"]
    for dim, _, label in DIMS:
        c = by_dim[dim]
        lines.append(f"| {label} | {c['reviewed']} | {c['changed']} | {c['changed'] / c['reviewed']:.0%} |" if c["reviewed"] else f"| {label} | 0 | 0 | - |")
    lines += ["", "## Flagged vs audit sample", "",
              "The audit-sample change rate estimates how often the AI is wrong on responses it did NOT flag.", "",
              "| Queue reason | Reviewed dimensions | Changed | Rate |", "|---|---|---|---|"]
    for reason in ("FLAGGED", "AUDIT_SAMPLE"):
        c = by_reason[reason]
        lines.append(f"| {reason} | {c['reviewed']} | {c['changed']} | {c['changed'] / c['reviewed']:.0%} |" if c["reviewed"] else f"| {reason} | 0 | 0 | - |")
    (review / "review_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("--allow-incomplete", action="store_true", help="Treat unreviewed rows as AI scores (for progress checks)")
    args = ap.parse_args()
    apply(args.run, args.allow_incomplete)


if __name__ == "__main__":
    main()
