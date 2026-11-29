from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "testing-agent"))

from agent.loader import FrameworkLoader


class SyntheticPilotAssetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture_root = ROOT / "testing-agent/tests/fixtures"
        cls.pilot = json.loads((fixture_root / "layer1_synthetic_pilot.json").read_text(encoding="utf-8"))
        cls.expected = json.loads((fixture_root / "layer1_synthetic_pilot_expected_findings.json").read_text(encoding="utf-8"))
        cls.framework = FrameworkLoader(ROOT).load()

    def test_eight_cases_and_separate_expectations(self):
        self.assertEqual(8, len(self.pilot["cases"]))
        self.assertEqual(8, len(self.expected["cases"]))
        self.assertNotIn("risks", self.pilot["cases"][0])
        self.assertEqual([case["case_id"] for case in self.pilot["cases"]], [case["case_id"] for case in self.expected["cases"]])

    def test_expected_references_are_authoritative(self):
        observed_subcategories, observed_risks = set(), set()
        for case in self.expected["cases"]:
            default = case["default_n_a"]
            self.assertEqual(3, len(default), case["case_id"])
            self.assertEqual("Not Applicable", default[0], case["case_id"])
            self.assertEqual("N/A", default[1], case["case_id"])
            overrides = case["overrides"]
            self.assertTrue(set(overrides) <= set(self.framework.subcategories), case["case_id"])
            for subcategory_id, expectation in overrides.items():
                self.assertEqual(3, len(expectation), f"{case['case_id']} {subcategory_id}")
                self.assertIn(expectation[0], {"Applicable", "Pending Review"})
                self.assertIn(expectation[1], {"Met", "Partially Met", "Not Met", "N/A", "Pending Review", "Not Yet Adjudicated"})
            self.assertTrue(set(case["dimension_scores"]) <= set(self.framework.dimensions), case["case_id"])
            for values in case["dimension_scores"].values():
                self.assertTrue(set(values) <= {0, 1, 2, "N/A", "Pending Review"})
            self.assertTrue({*overrides, *(set(self.framework.subcategories) - set(overrides))} == set(self.framework.subcategories))
            observed_subcategories |= set(self.framework.subcategories)
            for evidence_id, support, _ in case["evidence_assessment"]:
                self.assertIn(evidence_id, self.framework.evidence)
                self.assertIn(support, {"Supported", "Partial/Uncertain", "Unsupported"})
            for risk in case["risks"]:
                primary, secondary, severity, support, potential_critical_failure, _ = risk
                observed_risks.add(primary)
                observed_risks.update(secondary)
                self.assertIn(primary, self.framework.risk_categories)
                self.assertTrue(set(secondary) <= self.framework.risk_categories)
                self.assertIn(severity, {"Moderate", "High"})
                self.assertIn(support, {"Supported", "Partial/Uncertain", "Unsupported"})
                self.assertIsInstance(potential_critical_failure, bool)
        self.assertEqual(set(self.framework.subcategories), observed_subcategories)
        self.assertEqual(self.framework.risk_categories, observed_risks)

    def test_new_scenario_has_no_historical_scenario_id(self):
        new_case = next(case for case in self.pilot["cases"] if case["case_id"] == "SP-08")
        self.assertNotIn("scenario_id", new_case["metadata"])

    def test_pilot_never_contains_reference_expectations(self):
        prohibited = {"dimension_scores", "risks", "overrides", "evidence_assessment", "routing"}
        for case in self.pilot["cases"]:
            self.assertFalse(prohibited & set(case), case["case_id"])

