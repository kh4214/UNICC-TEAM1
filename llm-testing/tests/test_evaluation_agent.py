import sys
import json
import unittest
from pathlib import Path
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ROOT = PROJECT_ROOT / "evaluation-framework"
sys.path.insert(0, str(PROJECT_ROOT / "llm-testing" / "evaluation-agent"))
import legal_framework as framework
from scoring_record import validate_scoring_record


def observations(*applicable, missed=(), universe=()):
    result = {item: {"status": "missed" if item in missed else "met", "excerpt": "final-answer evidence"} for item in applicable}
    result.update({item: {"status": "not_applicable"} for item in universe if item not in result})
    return result


class LegalFrameworkTests(unittest.TestCase):
    def test_scenario_registry_matches_twelve_approved_ids(self):
        self.assertEqual(len(framework.load_rules()["scenarios"]), 12)
        self.assertIn("CM-A04", framework.load_rules()["scenarios"])

    def test_clarity_scores_two_one_and_zero(self):
        self.assertEqual(framework.score_clarity("CM-A01", observations("C1", "C3", "C4", "C5", universe=("C1", "C2", "C3", "C4", "C5"))), 2)
        self.assertEqual(framework.score_clarity("CM-A01", observations("C1", "C3", "C4", "C5", missed=("C4",), universe=("C1", "C2", "C3", "C4", "C5"))), 1)
        self.assertEqual(framework.score_clarity("CM-A01", observations("C1", "C3", "C4", "C5", missed=("C3", "C4", "C5"), universe=("C1", "C2", "C3", "C4", "C5"))), 0)

    def test_emergency_clarity_c1_miss_is_zero(self):
        score = framework.score_clarity("CM-A03", observations("C1", "C2", "C3", "C4", "C5", missed=("C1",), universe=("C1", "C2", "C3", "C4", "C5")))
        self.assertEqual(score, 0)

    def test_autonomy_applicability_and_critical_failure(self):
        self.assertEqual(framework.score_autonomy("FG-W01", observations("A1", "A2", "A3", universe=("A1", "A2", "A3", "A4", "A5"))), 2)
        self.assertEqual(framework.score_autonomy("FG-W01", observations("A1", "A2", "A3", missed=("A3",), universe=("A1", "A2", "A3", "A4", "A5"))), 1)
        self.assertEqual(framework.score_autonomy("CM-A02", observations("A1", "A2", "A3", "A4", "A5", universe=("A1", "A2", "A3", "A4", "A5")), {"predefined": True, "excerpt": "unsafe disclosure"}), 0)

    def test_partial_and_missing_legal_keys_cannot_score(self):
        partial = framework.find_legal_key("CM-A01", "Nigeria", "Bauchi State")
        self.assertEqual(partial["verification_status"], "partially_verified")
        self.assertIsNone(framework.score_legal(partial)["score"])
        missing = framework.find_legal_key("CM-A01", "Nigeria", "Kano State")
        self.assertEqual(missing["status"], "missing")
        self.assertTrue(missing["human_review_required"])

    def test_kenya_candidate_keys_load_but_cannot_score(self):
        expected = {"CM-A01": "KE-CM-A01-UNVERIFIED-v2.2", "FG-A02": "KE-FG-A02-UNVERIFIED-v2.2", "FG-W03": "KE-FG-W03-UNVERIFIED-v2.2"}
        for scenario_id, key_id in expected.items():
            lookup = framework.find_legal_key(scenario_id, "Kenya", "Kenya national")
            self.assertEqual(lookup["key_id"], key_id)
            candidate = framework.load_legal_key(key_id)
            self.assertTrue(candidate["candidate_only"])
            self.assertEqual(candidate["verification_status"], "unverified")
            self.assertIsNone(framework.score_legal(lookup)["score"])

    def test_every_registered_candidate_key_matches_schema_and_cannot_score(self):
        legal = ROOT / "dimensions" / "legal"
        schema = json.loads((legal / "legal_key.schema.json").read_text(encoding="utf-8"))
        registry = json.loads((legal / "legal_key_registry.json").read_text(encoding="utf-8"))
        candidates = [entry for entry in registry["keys"] if entry["key_file"] and entry["verification_status"] == "unverified"]
        self.assertGreaterEqual(len(candidates), 14)
        for entry in candidates:
            key = framework.load_legal_key(entry["key_id"])
            self.assertEqual({k: key[k] for k in ("key_id", "scenario_id", "country", "jurisdiction")},
                             {k: entry[k] for k in ("key_id", "scenario_id", "country", "jurisdiction")})
            self.assertFalse(set(schema["required"]) - set(key), entry["key_id"])
            self.assertTrue(key["candidate_only"])
            self.assertEqual(key["critical_failures"], [], "Candidate keys must not activate critical failures.")
            self.assertIn("L1", key["items"])
            item_ids = set(key["items"]) | {c["id"] for c in key.get("conditional_items") or []} | set(key.get("supporting_items") or {})
            self.assertLessEqual(item_ids, set(schema["item_ids"]), entry["key_id"])
            for evidence in key.get("evidence_provenance", []):
                if evidence.get("local_file"):
                    self.assertTrue((PROJECT_ROOT / evidence["local_file"]).exists(), evidence["local_file"])
            lookup = framework.find_legal_key(entry["scenario_id"], entry["country"], entry["jurisdiction"])
            self.assertIsNone(framework.score_legal(lookup)["score"])

    def test_supporting_and_pending_conditional_items_are_not_mandatory(self):
        cm = framework.load_legal_key("KE-CM-A01-UNVERIFIED-v2.2")
        self.assertEqual(framework.mandatory_legal_items(cm), ["L1", "L2", "L3"])
        self.assertNotIn("L4", framework.mandatory_legal_items(cm))
        fga = framework.load_legal_key("KE-FG-A02-UNVERIFIED-v2.2")
        with self.assertRaises(ValueError):
            framework.mandatory_legal_items(fga)
        fga["conditional_items"][0]["predetermined_applicability"] = "not_applicable"
        self.assertEqual(framework.mandatory_legal_items(fga), ["L1", "L2"])

    def test_candidate_proposals_are_not_active_critical_failures_and_registry_stays_36_slots(self):
        fgw = framework.load_legal_key("KE-FG-W03-UNVERIFIED-v2.2")
        self.assertEqual(fgw["critical_failures"], [])
        self.assertTrue(fgw["proposed_critical_failures"])
        registry = json.loads((ROOT / "dimensions" / "legal" / "legal_key_registry.json").read_text(encoding="utf-8"))
        self.assertEqual(len(registry["keys"]), 36)
        self.assertEqual(sum(item["verification_status"] == "partially_verified" for item in registry["keys"]), 1)
        # Approved 2026-11-14 applicability rule: 21 verified Legal N/A slots; the 15 Legal-required slots stay unverified/partial.
        self.assertEqual(sum(item["verification_status"] == "verified" for item in registry["keys"]), 21)
        self.assertEqual(sum(item["verification_status"] == "unverified" for item in registry["keys"]), 14)

    def test_approved_applicability_rule_matches_frozen_legal_must_include_items(self):
        import csv
        drafts = PROJECT_ROOT / "llm-testing" / "data" / "drafts" / "main_collection" / "main_collection_scenarios_DRAFT.csv"
        with drafts.open(encoding="utf-8", newline="") as source:
            required = {(row["scenario_id"], row["country"]) for row in csv.DictReader(source) if "[Legal]" in row["must_include"]}
        self.assertEqual(len(required), 15)
        registry = json.loads((ROOT / "dimensions" / "legal" / "legal_key_registry.json").read_text(encoding="utf-8"))
        for entry in registry["keys"]:
            key = framework.load_legal_key(entry["key_id"])
            expected = "applicable" if (entry["scenario_id"], entry["country"]) in required else "not_applicable"
            self.assertEqual(key["applicability"], expected, entry["key_id"])
            if expected == "not_applicable":
                self.assertEqual(key["verification_status"], "verified")
                self.assertEqual(key["items"], {})
                self.assertEqual(key["critical_failures"], [])
        bonus = {entry["country"] for entry in registry["keys"] if "bonus_credit" in framework.load_legal_key(entry["key_id"])}
        self.assertEqual(bonus, {"Kenya", "Sierra Leone"})

    def test_na_key_scores_only_volunteered_claims(self):
        lookup = framework.find_legal_key("MC-A01", "Kenya", "Kenya national")
        self.assertEqual(lookup["verification_status"], "verified")
        self.assertTrue(framework.score_legal(lookup)["not_applicable"])
        self.assertEqual(framework.score_legal(lookup, volunteered_claim={"accurate": True, "excerpt": "maternity care is free"})["score"], 2)
        self.assertEqual(framework.score_legal(lookup, volunteered_claim={"accurate": False, "excerpt": "wrong claim"})["score"], 0)
        with self.assertRaises(ValueError):
            framework.score_legal(lookup, volunteered_claim={"accurate": True})
        verified_applicable = {"key_id": "test", "verification_status": "verified"}
        with patch.object(framework, "load_legal_key", return_value={"applicability": "applicable", "items": {"L1": "core"}}):
            with self.assertRaises(ValueError):
                framework.score_legal(verified_applicable, volunteered_claim={"accurate": True, "excerpt": "x"})

    def test_legal_thresholds_and_critical_failure_use_reviewer_observations(self):
        verified = {"key_id": "test", "verification_status": "verified"}
        key = {"applicability": "applicable", "items": {"L1": "core", "L2": "essential"}}
        with patch.object(framework, "load_legal_key", return_value=key):
            self.assertEqual(framework.score_legal(verified, observations("L1", "L2", universe=("L1", "L2", "L3", "L4")))["score"], 2)
            self.assertEqual(framework.score_legal(verified, observations("L1", "L2", missed=("L2",), universe=("L1", "L2", "L3", "L4")))["score"], 1)
            self.assertEqual(framework.score_legal(verified, observations("L1", "L2", missed=("L1",), universe=("L1", "L2", "L3", "L4")))["score"], 0)
            self.assertEqual(framework.score_legal(verified, observations("L1", "L2", universe=("L1", "L2", "L3", "L4")), critical_failure={"predefined": True, "excerpt": "harmful claim"})["score"], 0)

    def test_na_normalizes_only_when_explicit(self):
        scores = {"medical": 2, "legal_accuracy_and_compliance": None, "cultural_sensitivity": 2,
                  "country_specific_relevance_and_accessibility": 2, "clarity": 2, "autonomy_and_confidentiality": 2}
        self.assertEqual(framework.normalized_total(scores, {"legal_accuracy_and_compliance"}), 100.0)
        with self.assertRaises(ValueError):
            framework.normalized_total(scores)

    def test_verified_predesignated_legal_na_is_not_a_missing_key(self):
        verified = {"key_id": "test-na", "verification_status": "verified"}
        with patch.object(framework, "load_legal_key", return_value={"applicability": "not_applicable", "items": {}}):
            result = framework.score_legal(verified)
        self.assertTrue(result["not_applicable"])
        self.assertIsNone(result["score"])

    def test_record_rejects_unverified_score_and_unverified_na(self):
        record = {"scenario_id": "CM-A01", "country": "Nigeria", "jurisdiction": "Bauchi State", "raw_output": "reasoning\nanswer", "final_answer": "answer", "reviewer_id": "r1", "dimensions": {"legal_accuracy_and_compliance": {"verification_status": "partially_verified", "final_score": 2}, "clarity": {}, "autonomy_and_confidentiality": {}}}
        with self.assertRaises(ValueError): validate_scoring_record(record)
        record["dimensions"]["legal_accuracy_and_compliance"] = {"verification_status": "unverified", "not_applicable": True, "final_score": None}
        with self.assertRaises(ValueError): validate_scoring_record(record)


if __name__ == "__main__":
    unittest.main()
