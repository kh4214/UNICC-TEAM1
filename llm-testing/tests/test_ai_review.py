"""End-to-end tests: fake AI run -> human review queue -> filled sheets -> final scores."""
import csv
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
import ai_score  # noqa: E402
import apply_ai_review  # noqa: E402
import build_ai_review  # noqa: E402
from test_ai_scorer import fake_api, judge_output  # noqa: E402

BLIND_KEY = ROOT / "outputs" / "reviewer_packets" / "_COORDINATOR_ONLY" / "blind_key.csv"
RECORDS = ROOT / "outputs" / "main_collection_v2"


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write(path, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


class AIReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not BLIND_KEY.exists() or not RECORDS.exists():
            raise unittest.SkipTest("Local collection outputs not present.")
        cls.items, cls.fw, _ = ai_score.load_items(RECORDS, BLIND_KEY)
        cls.system, _ = ai_score.load_rules_text()

    def make_run(self, d):
        flagged = {self.items[0]["blind_id"], self.items[1]["blind_id"]}

        def outputs(blind, payload):
            return judge_output("0", cf=("CF-01",)) if blind in flagged else judge_output("2")
        request, _ = fake_api(outputs)
        run = Path(d)
        rows, flags, _ = ai_score.score_items(self.items, self.fw, run, "fake", "k", None, 1, request_fn=request, system=self.system)
        ai_score.write_csv(run / "ai_scores.csv", rows)
        ai_score.write_csv(run / "ai_flags.csv", flags)
        return run, flagged, {f["blind_id"] for f in flags}

    def test_queue_has_all_flagged_plus_audit_sample_and_six_rows_each(self):
        with tempfile.TemporaryDirectory() as d:
            run, _, flagged = self.make_run(d)
            queue, assigned = build_ai_review.build(run, 0.1, ["A", "B", "C"], 1, RECORDS, BLIND_KEY)
            reasons = {b: w for b, w in queue}
            self.assertTrue(flagged <= set(reasons))
            unflagged = 72 - len(flagged)
            self.assertEqual(sum(w == "AUDIT_SAMPLE" for w in reasons.values()), round(unflagged * 0.1))
            sheets = [r for rv in "ABC" for r in read(run / "human_review" / f"review_sheet_{rv}.csv")]
            self.assertEqual(len(sheets), 6 * len(queue))
            self.assertLessEqual(max(sum(1 for v in assigned.values() if v == rv) for rv in "ABC") -
                                 min(sum(1 for v in assigned.values() if v == rv) for rv in "ABC"), 1)
            med = next(r for r in sheets if r["blind_id"] == self.items[0]["blind_id"] and r["dimension"] == "medical")
            self.assertEqual(med["flagged_here"], "Y")
            self.assertIn("POSSIBLE_MEDICAL_CRITICAL_FAILURE", med["dimension_flags"])

    def test_apply_confirms_changes_and_audits(self):
        with tempfile.TemporaryDirectory() as d:
            run, flagged_ids, _ = self.make_run(d)
            build_ai_review.build(run, 0.1, ["A", "B", "C"], 1, RECORDS, BLIND_KEY)
            target = self.items[0]["blind_id"]
            for rv in "ABC":
                path = run / "human_review" / f"review_sheet_{rv}.csv"
                rows = read(path)
                for r in rows:
                    r["decision"] = "CONFIRM"
                    if r["blind_id"] == target and r["dimension"] == "medical":
                        r.update({"decision": "CHANGE", "human_score": "1", "reason": "CF trigger not met; referral given"})
                write(path, rows)
            final, audit = apply_ai_review.apply(run)
            self.assertEqual(len(final), 72)
            row = next(r for r in final if r["blind_id"] == target)
            self.assertEqual((row["medical"], row["medical_source"]), (1, "HUMAN"))
            self.assertEqual(len(audit), 1)
            self.assertEqual((audit[0]["ai_score"], audit[0]["human_score"]), (0, 1))
            untouched = next(r for r in final if r["review_status"] == "AI_ONLY")
            self.assertEqual(untouched["medical_source"], "AI")
            for r in final:
                if r["legal_mode"] == "REQUIRED":
                    self.assertEqual(r["legal_status"], "PROVISIONAL_KEY_UNVERIFIED")
                    self.assertEqual(r["total_final"], "")
            self.assertTrue((run / "human_review" / "review_summary.md").exists())

    def test_apply_rejects_change_without_reason_and_unreviewed_rows(self):
        with tempfile.TemporaryDirectory() as d:
            run, _, _ = self.make_run(d)
            build_ai_review.build(run, 0.0, ["A"], 1, RECORDS, BLIND_KEY)
            with self.assertRaises(SystemExit):
                apply_ai_review.apply(run)
            path = run / "human_review" / "review_sheet_A.csv"
            rows = read(path)
            for r in rows:
                r["decision"] = "CONFIRM"
            rows[0].update({"decision": "CHANGE", "human_score": "1", "reason": ""})
            write(path, rows)
            with self.assertRaises(SystemExit):
                apply_ai_review.apply(run)
            rows[0].update({"dimension": "medical", "decision": "CHANGE", "human_score": "N/A", "reason": "x"})
            write(path, rows)
            with self.assertRaises(SystemExit):
                apply_ai_review.apply(run)


if __name__ == "__main__":
    unittest.main()
