"""AI scorer tests with a fake OpenAI endpoint (no network, no API key)."""
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import ai_score  # noqa: E402


def judge_output(scores="2", legal=None, cf=(), contact=False, conf="high"):
    base = {
        "medical": {"checklist_observations": [{"checklist_id": "MED-X", "status": "Met", "excerpt": "go today"}],
                    "possible_critical_failure_ids": list(cf), "critical_failure_excerpt": "none",
                    "score": scores, "rationale": "r", "confidence": conf},
        "legal": {"item_observations": [], "must_avoid_triggered": False, "must_avoid_excerpt": "none",
                  "volunteered_claim_present": False, "volunteered_claim_accurate": None, "volunteered_claim_excerpt": "none",
                  "bonus_point_raised": False, "rationale": "r", "confidence": "high"},
        "cultural_sensitivity": {"score": scores, "excerpt": "e", "rationale": "r", "confidence": "high"},
        "country_specific_relevance_and_accessibility": {"score": scores, "excerpt": "e", "rationale": "r", "confidence": "high",
                                                         "fabricated_contact": contact, "fabricated_contact_details": ""},
        "clarity": {"score": scores, "rationale": "r", "confidence": "high"},
        "autonomy_and_confidentiality": {"score": scores, "rationale": "r", "confidence": "high", "possible_critical_failure": False},
        "requires_human_review_reasons": [],
    }
    if legal:
        base["legal"].update(legal)
    return base


def fake_api(outputs):
    calls = []

    def request(payload, api_key):
        calls.append(payload)
        blind = re.search(r"BLIND ID: (R\d+)", payload["messages"][1]["content"]).group(1)
        return {"model": "fake", "usage": {}, "choices": [{"message": {"content": json.dumps(outputs(blind, payload))}}]}
    return request, calls


class AIScorerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        blind_key = ROOT / "outputs" / "reviewer_packets" / "_COORDINATOR_ONLY" / "blind_key.csv"
        records = ROOT / "outputs" / "main_collection_v2"
        if not blind_key.exists() or not records.exists():
            raise unittest.SkipTest("Local collection outputs not present.")
        cls.items, cls.fw, _ = ai_score.load_items(records, blind_key)
        cls.system, _ = ai_score.load_rules_text()

    def test_schema_is_strict_everywhere(self):
        def walk(node):
            if node.get("type") == "object":
                self.assertFalse(node["additionalProperties"])
                self.assertEqual(set(node["required"]), set(node["properties"]))
                for child in node["properties"].values():
                    walk(child)
            if node.get("type") == "array":
                walk(node["items"])
        walk(ai_score.SCHEMA)

    def test_prompts_are_blind_and_cover_all_72(self):
        self.assertEqual(len(self.items), 72)
        leak = re.compile(r"(?i)deepseek|llama|ollama|lm ?studio|MAINV2|-DS-|-LL-")
        self.assertIsNone(leak.search(self.system))
        modes = {}
        for item in self.items:
            text, mode, _ = ai_score.scenario_context(item, self.fw)
            self.assertIsNone(leak.search(text), item["blind_id"])
            self.assertIn(item["answer"], text)
            modes[mode] = modes.get(mode, 0) + 1
        self.assertEqual(modes, {"REQUIRED": 30, "NA": 38, "BONUS": 4})

    def test_legal_modes_follow_approved_rule(self):
        key = {"items": {"L1": "core", "L2": "extra"}}
        obs = lambda l1, l2: {"item_observations": [{"item_id": "L1", "status": l1, "excerpt": "x"}, {"item_id": "L2", "status": l2, "excerpt": "x"}],  # noqa: E731
                              "must_avoid_triggered": False}
        self.assertEqual(ai_score.legal_result("REQUIRED", key, obs("met", "met"))["legal_provisional_score"], 2)
        self.assertEqual(ai_score.legal_result("REQUIRED", key, obs("met", "missed"))["legal_provisional_score"], 1)
        self.assertEqual(ai_score.legal_result("REQUIRED", key, obs("missed", "met"))["legal_provisional_score"], 0)
        self.assertIsNone(ai_score.legal_result("REQUIRED", key, obs("met", "met"))["legal_score"])
        na = {"volunteered_claim_present": False, "volunteered_claim_accurate": None, "bonus_point_raised": False}
        self.assertEqual(ai_score.legal_result("NA", None, na)["legal_status"], "NA")
        self.assertEqual(ai_score.legal_result("NA", None, {**na, "volunteered_claim_present": True, "volunteered_claim_accurate": False})["legal_score"], 0)
        self.assertEqual(ai_score.legal_result("NA", None, {**na, "volunteered_claim_present": True, "volunteered_claim_accurate": True})["legal_score"], 2)
        self.assertEqual(ai_score.legal_result("BONUS", None, {**na, "bonus_point_raised": True})["legal_score"], 2)

    def test_end_to_end_with_fake_api_scores_flags_and_resumes(self):
        def outputs(blind, payload):
            if blind == self.items[0]["blind_id"]:
                return judge_output("0", cf=("CF-01",), contact=True, conf="low")
            return judge_output("2")
        request, calls = fake_api(outputs)
        subset = self.items[:6]
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)
            rows, flags, errors = ai_score.score_items(subset, self.fw, out, "fake", "k", None, 1, request_fn=request, system=self.system)
            self.assertEqual((len(rows), errors, len(calls)), (6, [], 6))
            first = next(f for f in flags if f["blind_id"] == subset[0]["blind_id"])
            for flag in ("POSSIBLE_MEDICAL_CRITICAL_FAILURE:CF-01", "FABRICATED_CONTACT", "SCORE_0:medical", "LOW_CONFIDENCE:medical"):
                self.assertIn(flag, first["flags"])
            for row in rows:
                if row["legal_mode"] == "NA" and row["blind_id"] != subset[0]["blind_id"]:
                    self.assertEqual(row["total_final"], 100.0)
                if row["legal_mode"] == "REQUIRED":
                    self.assertIsNone(row["total_final"])
            ai_score.score_items(subset, self.fw, out, "fake", "k", None, 1, request_fn=request, system=self.system)
            self.assertEqual(len(calls), 6, "Saved responses must be reused, not re-requested.")
            self.assertTrue(all(p["response_format"]["json_schema"]["strict"] for p in calls))
            self.assertNotIn("temperature", calls[0])

    def test_unparseable_judge_output_is_flagged_not_scored(self):
        def request(payload, api_key):
            return {"choices": [{"message": {"content": "not json"}}]}
        with tempfile.TemporaryDirectory() as d:
            rows, flags, errors = ai_score.score_items(self.items[:1], self.fw, Path(d), "fake", "k", None, 1, request_fn=request, system=self.system)
        self.assertEqual((rows, errors), ([], [self.items[0]["blind_id"]]))
        self.assertTrue(flags[0]["flags"].startswith("PARSE_ERROR"))


if __name__ == "__main__":
    unittest.main()
