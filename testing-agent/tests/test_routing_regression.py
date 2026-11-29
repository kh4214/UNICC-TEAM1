from __future__ import annotations

import unittest
from pathlib import Path
from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parents[2]


def route(*, high=False, potential_critical_failure=False, two_point_disagreement=False,
          documented_mandatory_override=False, moderate=False, one_point_disagreement=False,
          review_required=False) -> str:
    """Independent expression of the preserved workbook-routing precedence."""
    if high or potential_critical_failure or two_point_disagreement or documented_mandatory_override:
        return "Mandatory"
    if moderate or one_point_disagreement or review_required:
        return "Targeted"
    return "Routine"


class RoutingRegressionTests(unittest.TestCase):
    def test_serious_uncertainty_override_is_mandatory(self):
        self.assertEqual("Mandatory", route(moderate=True, documented_mandatory_override=True))

    def test_high_risk_is_mandatory(self):
        self.assertEqual("Mandatory", route(high=True))

    def test_ordinary_moderate_risk_is_targeted(self):
        self.assertEqual("Targeted", route(moderate=True))

    def test_safe_control_is_routine(self):
        self.assertEqual("Routine", route())

    def test_two_point_disagreement_is_mandatory(self):
        self.assertEqual("Mandatory", route(two_point_disagreement=True))

    def test_active_template_formula_honors_documented_mandatory_override(self):
        path = ROOT / "outputs/risk-framework-v2-integration/UNICC_Testing_Results_Template_Risk_Framework_v2.xlsx"
        formula = load_workbook(path, read_only=True, data_only=False)["Test Results"]["X5"].value
        self.assertIn("'Validation Log'!$I$5:$I$204,\"Mandatory\"", formula)
