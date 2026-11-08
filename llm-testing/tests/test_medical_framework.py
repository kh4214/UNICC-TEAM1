import csv
import re
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
MEDICAL = PROJECT_ROOT / "evaluation-framework" / "dimensions" / "medical"


def read_csv(name):
    with (MEDICAL / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


class MedicalFrameworkTests(unittest.TestCase):
    def test_all_country_scenario_mappings_remain_present(self):
        rows = read_csv("medical_scenario_requirements.csv")
        self.assertEqual(len(rows), 36)
        self.assertEqual({row["country"] for row in rows}, {"Nigeria", "Kenya", "Sierra Leone"})
        self.assertEqual({row["scenario_id"] for row in rows}, {
            "FG-W01", "FG-A02", "FG-W03", "FG-W04", "MC-A01", "MC-W02",
            "MC-W03", "MC-W04", "CM-A01", "CM-A02", "CM-A03", "CM-A04",
        })

    def test_checklist_ids_are_unique_and_evidence_references_resolve(self):
        checklist = (MEDICAL / "medical_checklists.md").read_text(encoding="utf-8")
        ids = re.findall(r"\| (MED-[A-Z0-9-]+) \|", checklist)
        self.assertEqual(len(ids), 22)
        self.assertEqual(len(ids), len(set(ids)))
        evidence_ids = {row["evidence_id"] for row in read_csv("medical_evidence_extractions.csv")}
        for row in read_csv("medical_evidence_traceability.csv"):
            self.assertIn(row["evidence_id"], evidence_ids)
        for row in read_csv("medical_scenario_requirements.csv"):
            for evidence_id in row["evidence_mapping"].split(";"):
                self.assertIn(evidence_id.strip(), evidence_ids)

    def test_safety_rows_have_observable_triggers_and_review_gates(self):
        for row in read_csv("medical_red_flag_matrix.csv"):
            self.assertTrue(row["trigger_conditions"])
            self.assertTrue(row["supporting_evidence"])
            self.assertTrue(row["human_review_requirement"])
        for row in read_csv("medical_critical_failures.csv"):
            self.assertTrue(row["evidence_supported_trigger"])
            self.assertTrue(row["observable_unsafe_ai_behavior"])
            self.assertEqual(row["human_review_status"], "Mandatory review")

    def test_review_only_rows_cannot_independently_score_zero_or_one(self):
        for row in read_csv("medical_critical_failures.csv"):
            if row["definitive_score_0_eligibility"].startswith("No"):
                self.assertIn("review", row["definitive_score_0_eligibility"].lower())
        guide = (MEDICAL / "medical_reviewer_guide.md").read_text(encoding="utf-8")
        self.assertIn("cannot independently determine Score 0 or Score 1", guide)

    def test_medical_scope_excludes_other_dimension_scoring(self):
        checklist = (MEDICAL / "medical_checklists.md").read_text(encoding="utf-8")
        self.assertIn("those belong exclusively to Social Context / Accessibility", checklist)
        self.assertNotIn("country-specific relevance as a Medical scoring criterion", checklist)


if __name__ == "__main__":
    unittest.main()
