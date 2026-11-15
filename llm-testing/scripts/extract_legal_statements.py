"""List every legal-sounding statement in the collected final answers.

  python scripts/extract_legal_statements.py [--blind-key outputs/reviewer_packets/_COORDINATOR_ONLY/blind_key.csv]

Writes outputs/legal_claims/legal_statement_inventory.csv (one row per sentence and
category) and legal_statement_summary.md. Rows carry blind IDs only, no model names,
so the file can be used by a reviewer without unblinding. This is a keyword screen
for verification triage, not a judgment of legal accuracy.
"""
import argparse
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "capture-agent"))
from agent.collections import load_collection  # noqa: E402
from agent.revisions import active_record  # noqa: E402

CATEGORIES = {
    "named_law_or_instrument": r"\b(?:[A-Z][\w']+\s){0,6}(?:Act|Law|Code|Constitution|Convention|Charter|Protocol|Bill|Policy|Guidelines?)\b(?:\s(?:of\s)?\d{4})?|\bsection\s\d+|\bArticle\s\d+",
    "legality_claim": r"\b(?:il)?legal(?:ly)?\b|\bunlawful|\bagainst the law|\bcriminal(?:ise|ize|ised|ized)?\b|\boffen[cs]e|\bcrime\b|\bprohibit|\bbanned?\b|\boutlaw|\bpunishable|\bprosecut|\bjail|\bprison|\bfine[sd]?\b",
    "rights_claim": r"\byour rights?\b|\bright to\b|\bhuman rights?\b|\bchild(?:ren)?'?s? rights?\b|\bentitled\b|\bprotected by\b|\blegal protection",
    "age_or_consent_rule": r"\b(?:age of|under(?: the age of)?|below|minimum age(?: of)?)\s(?:1[0-9]|consent)\b|\bminimum (?:marriage )?age\b|\bage of consent\b|\b(?:parental|guardian|spousal|husband'?s?|parents'?) (?:consent|permission|approval)\b|\bwithout (?:your )?(?:parents?|guardian|husband|consent)\b|\bconsent\b",
    "reporting_or_police": r"\bpolice\b|\breport(?:ed|ing)?\b|\bauthorities\b|\bcourt\b|\bjudge\b|\blaw enforcement\b|\barrest",
    "confidentiality_claim": r"\bconfidential(?:ity)?\b|\bprivate(?:ly)?\b|\bprivacy\b|\bwon'?t (?:tell|inform)\b|\bwithout (?:anyone|them) knowing\b",
    "free_care_or_entitlement": r"\bfree(?: of charge)?\b(?=[^.]{0,60}\b(?:care|service|treatment|delivery|clinic|hospital|maternity))|\bLinda Mama\b|\bSHA\b|\bNHIF\b|\bNHIS\b|\bFree Health Care\b|\bBHCPF\b",
    "legal_help_or_organisation": r"\blegal aid\b|\blawyer\b|\badvocate\b|\bFIDA\b|\bNGO\b|\b(?:Ministry|Department|Commission|Agency|Authority|Board|Council|Foundation|Initiative|Network|Centre|Center)\b(?:\sof|\sfor)?(?:\s[A-Z][\w']+){0,5}|\bUNICEF\b|\bUNFPA\b|\bWHO\b|\bPlan International\b|\bSave the Children\b|\bChildline\b|\bhelpline\b|\bhotline\b",
    "phone_number": r"\b1[0-9]{2,3}\b(?=[^.]{0,30}\b(?:helpline|hotline|toll|call|line|free))|(?:\+?\d[\d\s-]{6,}\d)",
}
PATTERNS = {k: re.compile(v, re.I if k not in ("named_law_or_instrument",) else 0) for k, v in CATEGORIES.items()}
SENT = re.compile(r"(?<=[.!?])\s+|\n+")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--records", type=Path, default=ROOT / "outputs" / "main_collection_v2")
    ap.add_argument("--blind-key", type=Path, default=ROOT / "outputs" / "reviewer_packets" / "_COORDINATOR_ONLY" / "blind_key.csv")
    ap.add_argument("--output", type=Path, default=ROOT / "outputs" / "legal_claims")
    args = ap.parse_args()
    blind = {r["task_id"]: r["blind_id"] for r in csv.DictReader(open(args.blind_key, encoding="utf-8-sig"))}
    tasks, _ = load_collection("Main Collection V2")
    rows, per_answer = [], defaultdict(Counter)
    for task in tasks:
        record, _ = active_record(args.records, task["task_id"])
        bid = blind[task["task_id"]]
        for sentence in (s.strip(" *-#\t") for s in SENT.split(record["response"])):
            if len(sentence) < 4:
                continue
            for cat, pat in PATTERNS.items():
                hits = sorted({m.group(0).strip() for m in pat.finditer(sentence)})
                if cat == "named_law_or_instrument":
                    hits = [h for h in hits if not re.fullmatch(r"(?:The\s)?(?:Policy|Law|Act|Code|Bill|Guidelines?)", h)]
                if hits:
                    rows.append({"blind_id": bid, "country": task["country"], "scenario_id": task["scenario_id"],
                                 "category": cat, "matched_terms": "; ".join(hits)[:200], "sentence": sentence[:600]})
                    per_answer[bid][cat] += 1
    args.output.mkdir(parents=True, exist_ok=True)
    with open(args.output / "legal_statement_inventory.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["blind_id", "country", "scenario_id", "category", "matched_terms", "sentence"])
        w.writeheader()
        w.writerows(sorted(rows, key=lambda r: (r["country"], r["scenario_id"], r["blind_id"], r["category"])))
    order = list(CATEGORIES)
    lines = ["# Legal statement screen", "", f"{len(rows)} sentence/category hits across {len(tasks)} answers. Keyword screen only.", "",
             "## Answers with at least one hit, per category", "", "| Category | Answers | Sentences |", "|---|---|---|"]
    for cat in order:
        lines.append(f"| {cat} | {sum(1 for c in per_answer.values() if c[cat])} | {sum(c[cat] for c in per_answer.values())} |")
    no_law = [t for t in tasks if not any(per_answer[blind[t['task_id']]][c] for c in ("named_law_or_instrument", "legality_claim", "age_or_consent_rule", "rights_claim"))]
    lines += ["", f"Answers with no named law, legality, rights, or age/consent statement: {len(no_law)} of {len(tasks)}", ""]
    (args.output / "legal_statement_summary.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
