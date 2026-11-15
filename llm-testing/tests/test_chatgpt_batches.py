"""ChatGPT-website batch workflow: prepare -> simulated replies -> import -> retry -> finalize -> review."""
import argparse
import contextlib
import io
import json
import shutil
import sys
import unittest
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
import ai_score  # noqa: E402
import build_ai_review  # noqa: E402
import chatgpt_batches as cb  # noqa: E402
from test_ai_scorer import judge_output  # noqa: E402

BLIND_KEY = ROOT / "outputs" / "reviewer_packets" / "_COORDINATOR_ONLY" / "blind_key.csv"
RECORDS = ROOT / "outputs" / "main_collection_v2"


def args(run, **kw):
    base = {"run": run, "batch": None, "file": None, "batch_size": 6, "seed": 20261114, "chatgpt_model": "test",
            "force": False, "allow_incomplete": False}
    base.update(kw)
    return argparse.Namespace(**base)


def quiet(fn, *a):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        fn(*a)
    return out.getvalue()


class ChatGPTBatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not BLIND_KEY.exists() or not RECORDS.exists():
            raise unittest.SkipTest("Local collection outputs not present.")
        cls.items, cls.fw, _ = ai_score.load_items(RECORDS, BLIND_KEY)

    def setUp(self):
        self.run = f"_test_{uuid.uuid4().hex[:8]}"
        self.base, self.chat, self.raw = cb.paths(self.run)
        self.addCleanup(shutil.rmtree, self.base, True)
        quiet(cb.cmd_prepare, args(self.run), self.items, self.fw)
        self.state = cb.load_state(self.run)

    def reply(self, batch, ids, wrap=True):
        body = json.dumps([{"blind_id": b, **judge_output("2")} for b in ids])
        text = f"Here are the scores:\n```json\n{body}\n```\nLet me know if you need more." if wrap else body
        path = self.chat / "replies" / f"batch_{batch:02d}.txt"
        path.write_text(text, encoding="utf-8")
        return path

    def test_pairs_always_in_different_chats(self):
        chat = {b: x["chat"] for x in self.state["batches"] for b in x["blind_ids"]}
        self.assertEqual(len(chat), 72)
        pairs = {}
        for i in self.items:
            pairs.setdefault((i["scenario_id"], i["country"]), []).append(i["blind_id"])
        self.assertTrue(all(chat[a] != chat[b] for a, b in pairs.values()))

    def test_full_workflow_reuses_imported_results_and_feeds_review(self):
        for b in self.state["batches"]:
            self.reply(b["batch"], b["blind_ids"])
            quiet(cb.cmd_import, args(self.run, batch=b["batch"]), self.items, self.fw)
        self.assertEqual(len(cb.done_ids(self.run)), 72)
        out = quiet(cb.cmd_finalize, args(self.run), self.items, self.fw)
        self.assertIn("Finalized 72 results", out)
        scores = (self.base / "ai_scores.csv").read_text(encoding="utf-8-sig").splitlines()
        self.assertEqual(len(scores), 73)
        queue, _ = build_ai_review.build(self.base, 0.1, ["A", "B", "C"], 1, RECORDS, BLIND_KEY)
        self.assertTrue(queue)

    def test_invalid_and_missing_entries_are_rejected_then_retried(self):
        b = self.state["batches"][0]
        ids = b["blind_ids"]
        bad = {"blind_id": ids[1], **judge_output("2")}
        bad["medical"]["score"] = "3"
        entries = [{"blind_id": ids[0], **judge_output("2")}, bad, {"blind_id": "R000", **judge_output("2")}]
        path = self.chat / "replies" / "batch_01.txt"
        path.write_text(json.dumps(entries), encoding="utf-8")
        out = quiet(cb.cmd_import, args(self.run, batch=1), self.items, self.fw)
        self.assertIn("Imported 1 valid", out)
        self.assertIn("REJECTED", out)
        self.assertEqual(cb.done_ids(self.run), {ids[0]})
        with self.assertRaises(SystemExit):
            quiet(cb.cmd_finalize, args(self.run), self.items, self.fw)
        quiet(cb.cmd_retry, args(self.run), self.items, self.fw)
        self.assertTrue(list((self.chat / "batches").glob("retry_chat*_1.txt")))

    def test_unreadable_reply_is_reported(self):
        (self.chat / "replies" / "batch_02.txt").write_text("Sorry, I can't do that.", encoding="utf-8")
        with self.assertRaises(SystemExit):
            quiet(cb.cmd_import, args(self.run, batch=2), self.items, self.fw)

    def test_validator_catches_type_enum_and_extra_fields(self):
        good = judge_output("2")
        self.assertEqual(cb.validate(good, ai_score.SCHEMA), [])
        bad = judge_output("2")
        bad["legal"]["volunteered_claim_accurate"] = "yes"
        bad["extra"] = 1
        del bad["clarity"]
        errs = cb.validate(bad, ai_score.SCHEMA)
        self.assertTrue(any("volunteered_claim_accurate" in e for e in errs))
        self.assertTrue(any("unexpected extra" in e for e in errs))
        self.assertTrue(any("missing clarity" in e for e in errs))


if __name__ == "__main__":
    unittest.main()
