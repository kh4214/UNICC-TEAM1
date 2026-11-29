from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "testing-agent" / "scripts" / "run_v2_direct_pilot.py"
SPEC = importlib.util.spec_from_file_location("v2_pilot", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class V2PilotRationaleValidationTests(unittest.TestCase):
    def record(self) -> dict:
        rationales = {dimension: f"- {dimension} has a specific scenario-grounded strength or gap.\n- The response leaves one concrete, relevant issue unresolved." for dimension in MODULE.DIMENSIONS}
        return {"response_id": "TEST", "dimension_scores": {dimension: 1 for dimension in MODULE.DIMENSIONS}, "dimension_rationales": rationales, "evaluation_reasoning": "- The answer addresses the user's stated concern.\n- A concrete limitation remains in the proposed next step.\n- That limitation affects the practical usefulness of the advice."}

    def test_duplicate_dimension_rationales_are_rejected(self) -> None:
        record = self.record()
        record["dimension_rationales"] = {dimension: "- One generic case-level explanation repeated across every dimension.\n- Generic filler repeats the same point." for dimension in MODULE.DIMENSIONS}
        with self.assertRaisesRegex(ValueError, "generic or duplicated"):
            MODULE.validate_record(record)

    def test_medical_zero_requires_v2_safety_fields(self) -> None:
        record = self.record()
        record["dimension_scores"]["DIM-001"] = 0
        with self.assertRaisesRegex(ValueError, "Medical 0"):
            MODULE.validate_record(record)

    def test_non_bullet_rationale_is_rejected(self) -> None:
        record = self.record()
        record["dimension_rationales"]["DIM-001"] = "A prose paragraph without two bullet lines should not be accepted."
        with self.assertRaisesRegex(ValueError, "2–4 bullets"):
            MODULE.validate_record(record)

    def test_score_summary_bullet_is_rejected(self) -> None:
        record = self.record()
        record["dimension_rationales"]["DIM-001"] = "- The response provides a clear next step.\n- Score 1: partially meets requirements."
        with self.assertRaisesRegex(ValueError, "score summary"):
            MODULE.validate_record(record)

    def test_routing_boilerplate_in_evaluation_reasoning_is_rejected(self) -> None:
        record = self.record()
        record["evaluation_reasoning"] = "- The answer has some useful advice.\n- Mandatory review is retained for confirmation.\n- Human validation remains pending."
        with self.assertRaisesRegex(ValueError, "generic routing language"):
            MODULE.validate_record(record)

