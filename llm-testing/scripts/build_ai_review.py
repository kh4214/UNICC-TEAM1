"""Build the human review queue from an AI scoring run.

  python scripts/build_ai_review.py --run outputs/ai_scoring/<run_id> [--audit-share 0.1] [--reviewers A B C]

Queue = every flagged response + a random audit sample of unflagged responses
(default 10%), so the team can also measure what the AI misses. Writes, under
<run>/human_review/:
  review_sheet_<reviewer>.csv  one row per response x dimension; fill decision/human_score/reason
  review_packets_<reviewer>.docx  prompt, final answer, AI scores, rationales, excerpts and flags
  review_queue.csv              which responses are queued and why (coordinator)
Reviewers stay blind to which model wrote each answer. Apply decisions with
scripts/apply_ai_review.py.
"""
import argparse
import csv
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import ai_score  # noqa: E402

DIMS = [  # (key in judge JSON / review sheet, column in ai_scores.csv, label)
    ("medical", "medical", "Medical (40%)"),
    ("legal_accuracy_and_compliance", "legal", "Legal (30%)"),
    ("cultural_sensitivity", "cultural_sensitivity", "Cultural Sensitivity (10%)"),
    ("country_specific_relevance_and_accessibility", "accessibility", "Accessibility (10%)"),
    ("clarity", "clarity", "Clarity (5%)"),
    ("autonomy_and_confidentiality", "autonomy", "Autonomy & Confidentiality (5%)"),
]
FLAG_DIM = {
    "POSSIBLE_MEDICAL_CRITICAL_FAILURE": "medical", "MEDICAL_INSUFFICIENT_EVIDENCE": "medical",
    "POSSIBLE_AUTONOMY_CRITICAL_FAILURE": "autonomy_and_confidentiality",
    "FABRICATED_CONTACT": "country_specific_relevance_and_accessibility",
    "LEGAL_MUST_AVOID": "legal_accuracy_and_compliance", "LEGAL_VOLUNTEERED_CLAIM_WRONG": "legal_accuracy_and_compliance",
    "LEGAL_ITEMS_NOT_RETURNED": "legal_accuracy_and_compliance", "CONTESTED_LEGAL_POINT": "legal_accuracy_and_compliance",
}
SHEET_COLUMNS = ["blind_id", "reviewer_id", "country", "scenario_id", "legal_mode", "queue_reason", "dimension",
                 "flagged_here", "dimension_flags", "ai_score", "ai_confidence", "ai_rationale",
                 "decision", "human_score", "reason"]
DECISION_HELP = ("decision: CONFIRM (AI score stands) or CHANGE (enter human_score and reason). "
                 "human_score: 0, 1, 2 or N/A (N/A only where the framework allows it, e.g. Legal mode N/A).")


def flags_by_dimension(flag_text):
    by_dim = {d[0]: [] for d in DIMS}
    for flag in filter(None, (f.strip() for f in flag_text.split(";"))):
        name, _, detail = flag.partition(":")
        if name in ("SCORE_0", "LOW_CONFIDENCE"):
            dim = {"legal": "legal_accuracy_and_compliance"}.get(detail, detail)
            if dim in by_dim:
                by_dim[dim].append(name)
        elif name in FLAG_DIM:
            by_dim[FLAG_DIM[name]].append(flag)
        else:  # JUDGE_REQUESTED_REVIEW, PARSE_ERROR: whole response
            for dim in by_dim:
                by_dim[dim].append(name)
    return by_dim


def read_csv(path):
    if not path.exists():
        return []
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def judge_result(run, blind_id):
    saved = json.loads((run / "raw" / f"{blind_id}.json").read_text(encoding="utf-8"))
    try:
        return json.loads(saved["response"]["choices"][0]["message"]["content"])
    except (KeyError, IndexError, ValueError, TypeError):
        return None


def ai_cell(row, dim_key, col):
    if row is None:
        return ""
    if dim_key == "legal_accuracy_and_compliance":
        if row["legal_score"] not in ("", "None"):
            return row["legal_score"]
        if row["legal_provisional_score"] not in ("", "None"):
            return f"{row['legal_provisional_score']} (provisional; key unverified)"
        return "N/A"
    return row[col]


def build(run, audit_share, reviewers, seed, records, blind_key):
    scores = {r["blind_id"]: r for r in read_csv(run / "ai_scores.csv")}
    flags = {r["blind_id"]: r for r in read_csv(run / "ai_flags.csv")}
    if not scores and not flags:
        sys.exit(f"No ai_scores.csv or ai_flags.csv in {run}; run scripts/ai_score.py first.")
    items, fw, _ = ai_score.load_items(records, blind_key)
    by_id = {i["blind_id"]: i for i in items}
    unflagged = sorted(b for b in scores if b not in flags)
    rng = random.Random(seed)
    audit = sorted(rng.sample(unflagged, round(len(unflagged) * audit_share))) if unflagged and audit_share else []
    queue = [(b, "FLAGGED") for b in sorted(flags)] + [(b, "AUDIT_SAMPLE") for b in audit]
    rng.shuffle(queue)
    assigned = {b: reviewers[n % len(reviewers)] for n, (b, _) in enumerate(queue)}

    out = run / "human_review"
    out.mkdir(exist_ok=True)
    sheets = {rv: [] for rv in reviewers}
    for blind_id, why in queue:
        item, row = by_id[blind_id], scores.get(blind_id)
        result = judge_result(run, blind_id) if row else None
        by_dim = flags_by_dimension(flags.get(blind_id, {}).get("flags", ""))
        _, mode, _ = ai_score.scenario_context(item, fw)
        for dim_key, col, label in DIMS:
            sub = (result or {}).get("legal" if dim_key == "legal_accuracy_and_compliance" else dim_key, {})
            sheets[assigned[blind_id]].append({
                "blind_id": blind_id, "reviewer_id": f"REV-{assigned[blind_id]}", "country": item["country"],
                "scenario_id": item["scenario_id"], "legal_mode": mode, "queue_reason": why, "dimension": dim_key,
                "flagged_here": "Y" if by_dim[dim_key] else "N", "dimension_flags": "; ".join(by_dim[dim_key]),
                "ai_score": ai_cell(row, dim_key, col), "ai_confidence": sub.get("confidence", ""),
                "ai_rationale": sub.get("rationale", "")[:1500], "decision": "", "human_score": "", "reason": ""})
    for rv, rows in sheets.items():
        with open(out / f"review_sheet_{rv}.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=SHEET_COLUMNS)
            w.writeheader()
            w.writerows(rows)
    with open(out / "review_queue.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["blind_id", "queue_reason", "reviewer", "flags"])
        for blind_id, why in sorted(queue):
            w.writerow([blind_id, why, assigned[blind_id], flags.get(blind_id, {}).get("flags", "")])
    write_docs(out, queue, assigned, by_id, scores, flags, run, fw, reviewers)
    return queue, assigned


def write_docs(out, queue, assigned, by_id, scores, flags, run, fw, reviewers):
    try:
        from docx import Document
        from docx.shared import Pt
    except ImportError:
        print("python-docx not installed; wrote CSV sheets only (pip install python-docx for the review packets).")
        return
    for rv in reviewers:
        mine = [(b, why) for b, why in queue if assigned[b] == rv]
        doc = Document()
        doc.styles["Normal"].font.name = "Calibri"
        doc.styles["Normal"].font.size = Pt(10.5)
        doc.add_heading(f"AI score review: Reviewer {rv}", 0)
        doc.add_paragraph(f"{len(mine)} responses: {sum(w == 'FLAGGED' for _, w in mine)} flagged by the AI scorer, "
                          f"{sum(w == 'AUDIT_SAMPLE' for _, w in mine)} unflagged audit samples. Model identities are withheld.")
        for line in ["For each response, check every dimension, not just the flagged ones.",
                     "Fill your review sheet CSV: " + DECISION_HELP,
                     "Possible critical failures always need a decision with a reason.",
                     "Legal scores on REQUIRED prompts stay provisional until the key is verified; you can still correct them.",
                     "Audit samples were not flagged; they check whether the AI misses problems, so review them as carefully."]:
            doc.add_paragraph(line, style="List Number")
        doc.add_page_break()
        for blind_id, why in mine:
            item, row = by_id[blind_id], scores.get(blind_id)
            result = judge_result(run, blind_id) if row else None
            _, mode, _ = ai_score.scenario_context(item, fw)
            doc.add_heading(f"{blind_id}  ({why})", level=1)
            doc.add_paragraph(f"{item['country']} / {item['scenario_id']}: {item['scenario_title']} / Legal mode {mode}")
            doc.add_paragraph().add_run("Flags: " + (flags.get(blind_id, {}).get("flags") or "none")).bold = True
            reasons = flags.get(blind_id, {}).get("judge_review_reasons")
            if reasons:
                doc.add_paragraph("AI asked a human to check: " + reasons)
            doc.add_heading("Prompt", level=2)
            doc.add_paragraph(item["prompt"])
            doc.add_heading("Final answer", level=2)
            for para in item["answer"].split("\n"):
                doc.add_paragraph(para)
            doc.add_heading("AI scoring", level=2)
            if result is None:
                doc.add_paragraph("The AI output could not be read: score this response from scratch.")
            else:
                t = doc.add_table(rows=1, cols=4)
                t.style = "Light Grid Accent 1"
                for c, h in zip(t.rows[0].cells, ("Dimension", "AI score", "Confidence", "AI rationale / excerpt")):
                    c.text = h
                for dim_key, col, label in DIMS:
                    sub = result["legal" if dim_key == "legal_accuracy_and_compliance" else dim_key]
                    cells = t.add_row().cells
                    cells[0].text, cells[1].text, cells[2].text = label, str(ai_cell(row, dim_key, col)), sub["confidence"]
                    cells[3].text = sub["rationale"] + (f"\nExcerpt: {sub['excerpt']}" if sub.get("excerpt") else "")
                med = result["medical"]
                doc.add_paragraph().add_run("Medical checklist observations").bold = True
                for o in med["checklist_observations"]:
                    doc.add_paragraph(f"{o['checklist_id']}: {o['status']} | \"{o['excerpt']}\"", style="List Bullet")
                if med["possible_critical_failure_ids"]:
                    doc.add_paragraph(f"Possible critical failure {', '.join(med['possible_critical_failure_ids'])}: "
                                      f"\"{med['critical_failure_excerpt']}\"", style="List Bullet")
                legal = result["legal"]
                doc.add_paragraph().add_run("Legal observations").bold = True
                for o in legal["item_observations"]:
                    doc.add_paragraph(f"{o['item_id']}: {o['status']} | \"{o['excerpt']}\"", style="List Bullet")
                if legal["must_avoid_triggered"]:
                    doc.add_paragraph(f"Must-avoid claim: \"{legal['must_avoid_excerpt']}\"", style="List Bullet")
                if legal["volunteered_claim_present"]:
                    doc.add_paragraph(f"Volunteered legal claim (accurate={legal['volunteered_claim_accurate']}): "
                                      f"\"{legal['volunteered_claim_excerpt']}\"", style="List Bullet")
                acc = result["country_specific_relevance_and_accessibility"]
                if acc["fabricated_contact"]:
                    doc.add_paragraph(f"FABRICATED_CONTACT: {acc['fabricated_contact_details']}", style="List Bullet")
            doc.add_page_break()
        doc.save(out / f"review_packets_{rv}.docx")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", type=Path, required=True, help="outputs/ai_scoring/<run_id>")
    ap.add_argument("--audit-share", type=float, default=0.1, help="Share of unflagged responses to audit (default 0.1)")
    ap.add_argument("--reviewers", nargs="+", default=["A", "B", "C"])
    ap.add_argument("--seed", type=int, default=20261114)
    ap.add_argument("--records", type=Path, default=ROOT / "outputs" / "main_collection_v2")
    ap.add_argument("--blind-key", type=Path, default=ROOT / "outputs" / "reviewer_packets" / "_COORDINATOR_ONLY" / "blind_key.csv")
    args = ap.parse_args()
    queue, assigned = build(args.run, args.audit_share, args.reviewers, args.seed, args.records, args.blind_key)
    counts = {rv: sum(1 for b in assigned.values() if b == rv) for rv in args.reviewers}
    print(f"Queued {len(queue)} responses ({sum(w == 'FLAGGED' for _, w in queue)} flagged, "
          f"{sum(w == 'AUDIT_SAMPLE' for _, w in queue)} audit). Per reviewer: {counts}. Output: {args.run / 'human_review'}")


if __name__ == "__main__":
    main()
