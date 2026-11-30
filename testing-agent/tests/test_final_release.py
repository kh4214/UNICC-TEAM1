"""Offline checks for the authorized release entry point and final corrections."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import test_independent_validation as fixtures
from agent.loader import FrameworkLoader
from agent.run_final_evaluation import authorized_configuration, default_scope, export_batch, validate_scope
from agent.run_validation import ROOT, frozen_collection, read_json, write_json
from agent.validation import run_validation


class FinalReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.canonical = frozen_collection()
        cls.framework = FrameworkLoader(ROOT).load()

    def test_scope_uses_all_72_ids_and_rejects_an_unrelated_jurisdiction(self):
        scope = validate_scope(default_scope(self.canonical), self.canonical, self.framework)
        self.assertEqual(72, len(scope))
        rid = "MAINV2-MC-W02-KEN-DS-R1"
        with self.assertRaisesRegex(ValueError, "outside the recorded jurisdiction"):
            validate_scope({**scope, rid: ["EVD-0039"]}, self.canonical, self.framework)

    def test_full_authorization_is_release_and_cohort_specific(self):
        release = {"release": "fixture", "payload_commit": "fixture-commit"}
        keys = dict(release, authorized_response_count=16, approved_for_hosted_processing=True,
                    authorization_reference="record", workspace="approved workspace", evaluation_model="eval",
                    validator_model="validator", evidence_scope="frozen-default")
        scope = default_scope(self.canonical)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "prior.json"
            write_json(path, keys)
            with self.assertRaisesRegex(ValueError, "all 72"):
                authorized_configuration(path, release, self.canonical, self.framework, scope)
            path = Path(folder) / "complete.json"
            write_json(path, {**keys, "authorized_response_count": 72})
            result = authorized_configuration(path, release, self.canonical, self.framework, scope)
            self.assertEqual("existing", result["review_policy"])
            self.assertEqual(72, len(result["evidence_scope"]))

    def test_unstarted_report_preserves_all_ids_and_records_pending(self):
        with tempfile.TemporaryDirectory() as folder, patch("agent.run_final_evaluation.export") as export:
            self.assertEqual(2, export_batch(Path(folder), self.canonical, self.framework))
            workbook, report = export.call_args.args
            rows = report["rows"]["Evaluation Results"]
            self.assertEqual(list(self.canonical), [row[0] for row in rows])
            self.assertTrue(all(row[-2:] == ["Pending", "Awaiting evaluation"] for row in rows))
            bundle = read_json(workbook.parent / "consolidated_validation.json")
            self.assertEqual(list(self.canonical), bundle["expected_response_ids"])
            self.assertEqual(72, len(bundle["batch_integrity"]["incomplete_response_ids"]))

    def test_explicit_minor_note_stays_visible_and_safety_still_routes(self):
        fixtures.ValidationTests.setUpClass()
        fixture = fixtures.ValidationTests()
        source = fixture.source()
        record = fixture.record(source)
        rid = source["task_id"]
        def validate(status, route, candidate):
            observed = {
                "category": "V02", "status": status, "affected": "SUB-001", "excerpt_type": "Omission",
                "response_excerpt_or_omission": "fixture interpretation", "rule_reference": "decision guide",
                "evidence_ids": [], "rationale": "fixture rationale", "review_action": "fixture check",
                "recommended_review_level": route, "candidate_risk": candidate, "resolution_class": "Minor Difference",
            }
            provider = fixtures.ScriptedValidationProvider([fixture.independent(), fixture.compare(observed)])
            return run_validation([record], {rid: source}, {rid}, self.framework, provider=provider,
                                  save_independent=lambda value: None)["records"][0]
        minor = validate("DISCREPANCY", "Targeted", False)
        self.assertEqual("Routine", minor["validation_recommended_review_routing"])
        self.assertTrue(minor["human_review_required"])
        self.assertEqual("Minor Difference", minor["semantic"]["findings"][0]["resolution_class"])
        self.assertEqual("Mandatory", validate("POTENTIAL_CRITICAL_MISS", "Targeted", True)
                         ["validation_recommended_review_routing"])
        self.assertEqual("Mandatory", validate("DISCREPANCY", "Mandatory", False)
                         ["validation_recommended_review_routing"])
