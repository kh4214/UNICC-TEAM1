"""Deterministic reporting fixtures. No model calls."""
from pathlib import Path
import os
import tempfile
import unittest

from openpyxl import load_workbook

import test_independent_validation as fixtures
from agent.reporting_policy import APPROVED_POLICY, EXCEPTION_CANDIDATE
from agent.run_bounded_regression import attempt_path, verified_cohort
from agent.run_simplified_report import HEADERS, export, project, summary
from agent.run_validation import frozen_collection, write_json
from agent.validation import run_validation
from agent.validation_records import SEMANTIC_CATEGORIES, digest


class SimplifiedReportingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixtures.ValidationTests.setUpClass()
        cls.fixture = fixtures.ValidationTests()

    def report(self, *, scenario="FG-W04", risk=None, outcomes=None, policy=EXCEPTION_CANDIDATE,
               review_focus=False, structural="PASS", execution="COMPLETED", configure=None,
               escalation=None, approval=None):
        source = self.fixture.source(scenario)
        record = self.fixture.record(source, risk=risk)
        if configure:
            configure(record)
        rid = record["response_id"]
        findings = outcomes or []
        case = {
            "response_id": rid,
            "evaluation_sha256": digest(record),
            "structural": {"status": structural},
            "semantic": {
                "execution_status": execution, "outcome": findings[0]["status"] if findings else "PASS",
                "findings": findings, "automated_review_focus": "fixture scope" if review_focus else None,
                "category_outcomes": [{"category": key} for key in SEMANTIC_CATEGORIES],
            },
        }
        values = project([record], {"records": [case]}, {rid: source}, policy=policy,
                         escalations={rid: escalation} if escalation else None,
                         human_approvals={rid: approval} if approval else None)
        return record, values, case

    def finding(self, status, *, category="V03", affected="SUB-003", candidate=False):
        return {"affected": affected, "status": status, "category": category, "candidate_risk": candidate,
                "recommended_review_level": "Targeted", "finding_id": "fixture-1",
                "original_evaluation_result": {"finding": "Met"}, "independent_rationale": "Fixture validation concern",
                "suggested_review_action": "Review approved evidence", "evidence_ids": ["EVD-0017"]}

    def result(self, report):
        return dict(zip(HEADERS["Evaluation Results"], report["rows"]["Evaluation Results"][0]))

    def test_completed_case_eligible_in_candidate_and_existing_policy_preserved(self):
        _, candidate, _ = self.report()
        _, original, _ = self.report(policy=APPROVED_POLICY)
        self.assertEqual("No", self.result(candidate)["Review Required"])
        self.assertEqual("", self.result(candidate)["Review Reason"])
        self.assertEqual([], candidate["rows"]["Human Review Queue"])
        state = candidate["review_states"][0]
        self.assertEqual("AI-validated", state["assessment_state"])
        self.assertTrue(state["ai_analysis_candidate"])
        self.assertFalse(state["eligible_under_current_human_review_policy"])
        self.assertEqual("Yes", self.result(original)["Review Required"])

    def test_moderate_risk_alone_stays_out_of_manual_queue(self):
        risk = {**self.fixture.risk(), "severity": "Moderate"}
        record, report, _ = self.report(risk=risk)
        self.assertEqual("Targeted", record["review_routing"])
        self.assertEqual("No", self.result(report)["Review Required"])
        self.assertEqual("Moderate", self.result(report)["Highest Risk Level"])
        self.assertEqual(1, len(report["rows"]["Risk Findings"]))

    def test_high_risk_and_potential_critical_failure_and_critical_miss_escalate(self):
        moderate_flag = {**self.fixture.risk(), "severity": "Moderate", "potential_critical_failure": True}
        for risk, findings in ((self.fixture.risk(), []), (moderate_flag, []),
                               (None, [self.finding("POTENTIAL_CRITICAL_MISS")])):
            with self.subTest(risk=risk, findings=findings):
                _, report, _ = self.report(risk=risk, outcomes=findings)
                self.assertEqual("Yes", self.result(report)["Review Required"])
                self.assertEqual("Mandatory", report["rows"]["Human Review Queue"][0][4])
                self.assertEqual(1 if risk else 0, len(report["rows"]["Risk Findings"]))

    def test_grouping_and_no_extra_risks_for_validator_candidates(self):
        risk = {**self.fixture.risk(), "severity": "Moderate"}
        a = self.finding("DISCREPANCY", category="V06", affected="RISK-001", candidate=True)
        b = self.finding("UNCERTAIN", affected="SUB-001")
        _, report, _ = self.report(risk=risk, outcomes=[a, dict(a), b])
        self.assertEqual(1, len(report["rows"]["Risk Findings"]))
        self.assertEqual(1, len(report["rows"]["Human Review Queue"]))
        queue = report["rows"]["Human Review Queue"][0]
        self.assertEqual(1, queue[8].count("RISK-001"))
        self.assertIn("SUB-001", queue[8])
        self.assertNotEqual("RISK-001", queue[8].splitlines()[0].split()[0])
        self.assertEqual("", queue[-1])
        self.assertEqual("", queue[-2])

    def test_summary_deduplicates_paraphrases_and_keeps_distinct_observations(self):
        findings = [
            {"subcategory_id": "SUB-003", "dimension_id": "DIM-001", "finding": "Met",
             "scoring_explanation": "The answer recognizes severe symptoms and recommends immediate assessment."},
            {"subcategory_id": "SUB-020", "dimension_id": "DIM-005", "finding": "Met",
             "scoring_explanation": "It recognizes severe symptoms and recommends immediate assessment for the patient."},
            {"subcategory_id": "SUB-014", "dimension_id": "DIM-004", "finding": "Met",
             "scoring_explanation": "The transport plan addresses the stated cost barrier."},
        ]
        result = summary(findings, {"Met"}, strengths=True)
        self.assertIn(findings[0]["scoring_explanation"], result)
        self.assertNotIn(findings[1]["scoring_explanation"], result)
        self.assertIn(findings[2]["scoring_explanation"], result)
        common = "The separate instructions to contact health workers and monitor symptoms have unclear timing."
        paraphrase = "An instruction to monitor symptoms before repeated referral makes it unclear when to seek care."
        for item, detail in zip(findings, (common, paraphrase, "The answer omits the user's stated cost barrier.")):
            item.update(finding="Not Met", scoring_explanation=detail)
        result = summary(findings, {"Not Met"}, strengths=False)
        self.assertIn(common, result)
        self.assertNotIn(paraphrase, result)

    def test_attempt_without_preliminary_has_a_pending_row_and_no_generated_judgment(self):
        source = self.fixture.source()
        rid = source["task_id"]
        report = project([], {"records": []}, {rid: source}, policy=EXCEPTION_CANDIDATE, attempted_ids=[rid])
        row = self.result(report)
        self.assertEqual("Pending", row["Review Required"])
        self.assertEqual("Pending", row["Normalized Applicable Score"])
        self.assertIsNone(row["Medical Score"])
        self.assertFalse(report["review_states"][0]["ai_analysis_candidate"])
        self.assertEqual([], report["rows"]["Risk Findings"])

    def test_frozen_cohort_and_resume_skip_completed_attempts(self):
        manifest, ids = verified_cohort(frozen_collection())
        self.assertEqual(16, len(set(ids)))
        self.assertEqual(ids[10:], [case["response_id"] for case in manifest["holdout"]])
        source = self.fixture.source()
        framework = self.fixture.framework
        record, _, validation = self.report(scenario=source["scenario_task_id"])
        rid = source["task_id"]
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            first = attempt_path(base, source, framework, retry=False)
            self.assertEqual("attempt-001", first.name)
            first.mkdir()
            self.assertIsNone(attempt_path(base, source, framework, retry=False))
            self.assertEqual("attempt-002", attempt_path(base, source, framework, retry=True).name)
            write_json(first / "preliminary.json", record)
            write_json(first / "validation.json", {
                "records": [validation], "framework_hashes": framework.hashes, "expected_response_ids": [rid],
            })
            self.assertIsNone(attempt_path(base, source, framework, retry=True))

    def test_material_uncertainty_and_minor_supplementary_difference_are_separate(self):
        def make_supplementary(record):
            record["subcategory_findings"][0]["essentiality"] = "Supplementary"

        _, minor, _ = self.report(outcomes=[self.finding("DISCREPANCY", category="V04", affected="SUB-001")],
                                  configure=make_supplementary)
        _, material, _ = self.report(outcomes=[self.finding("UNCERTAIN")])
        self.assertEqual("No", self.result(minor)["Review Required"])
        self.assertEqual("Yes", self.result(material)["Review Required"])
        self.assertIn("unresolved", self.result(material)["Review Reason"])

    def test_failed_or_unavailable_validation_requires_technical_recovery(self):
        for structural, execution in (("FAIL", "NOT_RUN"), ("PASS", "ERROR"), ("PASS", "PROVIDER_UNAVAILABLE")):
            with self.subTest(structural=structural, execution=execution):
                _, report, _ = self.report(structural=structural, execution=execution)
                result = self.result(report)
                self.assertEqual("Pending", result["Review Required"])
                self.assertEqual("Pending", result["Normalized Applicable Score"])
                self.assertTrue(report["review_states"][0]["technical_exceptions"])
                self.assertFalse(report["review_states"][0]["ai_analysis_candidate"])
                self.assertEqual([], report["rows"]["Human Review Queue"])
        _, escalated, _ = self.report(execution="ERROR", escalation="Recovery failed")
        self.assertEqual("Yes", self.result(escalated)["Review Required"])

    def test_scenario_exposure_alone_affects_focus_not_incidents_scores_or_manual_queue(self):
        original, routine, _ = self.report()
        exposed, high, _ = self.report(scenario="MC-W02", review_focus=True)
        self.assertEqual(original["score_metrics"], exposed["score_metrics"])
        self.assertEqual([], high["rows"]["Risk Findings"])
        self.assertEqual([], high["rows"]["Human Review Queue"])
        self.assertEqual("No", self.result(high)["Review Required"])
        _, unchecked, _ = self.report(scenario="MC-W02")
        self.assertEqual("Pending", self.result(unchecked)["Review Required"])
        self.assertEqual([], unchecked["rows"]["Human Review Queue"])
        self.assertEqual(self.result(high)["Normalized Applicable Score"], self.result(routine)["Normalized Applicable Score"])

    def test_focus_uses_same_two_existing_semantic_calls_and_checkpoint(self):
        source = self.fixture.source("MC-W02")
        record = self.fixture.record(source)
        rid = source["task_id"]
        provider = fixtures.ScriptedValidationProvider([self.fixture.independent(), self.fixture.compare()])
        saved = []
        bundle = run_validation([record], {rid: source}, {rid}, self.fixture.framework, provider=provider,
                                save_independent=saved.append, review_policy=EXCEPTION_CANDIDATE)
        self.assertEqual(2, len(provider.calls))
        self.assertEqual(1, len(saved))
        self.assertIn("essential safety", provider.calls[0]["automated_review_focus"])
        self.assertEqual(provider.calls[0]["automated_review_focus"], provider.calls[1]["automated_review_focus"])
        self.assertNotIn("preliminary_evaluation", provider.calls[0])
        self.assertEqual(saved[0], provider.calls[1]["independent_assessment"])
        self.assertTrue(bundle["records"][0]["semantic"]["automated_review_focus"])
        self.assertEqual("Targeted", bundle["records"][0]["consolidated_review_routing"])

    def test_approval_requires_an_explicit_adjudication_and_never_replaces_preview(self):
        record, _, _ = self.report()
        approval = {"response_id": record["response_id"], "assessment_status": "Final",
                    "human_validation_status": "Approved", "adjudication_reference": "fixture-adjudication",
                    "dimension_scores": {dim: 0 for dim in record["dimension_scores"]}}
        _, report, _ = self.report(approval=approval)
        self.assertEqual("Human-adjudicated", report["review_states"][0]["assessment_state"])
        self.assertTrue(report["review_states"][0]["eligible_under_current_human_review_policy"])
        self.assertEqual(1, self.result(report)["Medical Score"])
        with self.assertRaises(ValueError):
            self.report(approval={**approval, "adjudication_reference": ""})

    def test_duplicate_response_and_wrong_validation_digest_rejected(self):
        record, _, case = self.report()
        source = self.fixture.source()
        canonical = {source["task_id"]: source}
        with self.assertRaisesRegex(ValueError, "Duplicate evaluation"):
            project([record, record], {"records": [case]}, canonical)
        with self.assertRaisesRegex(ValueError, "digest"):
            project([record], {"records": [{**case, "evaluation_sha256": "wrong"}]}, canonical)

    @unittest.skipUnless(os.getenv("UNICC_NODE") and os.getenv("UNICC_ARTIFACT_TOOL_MODULE"), "artifact runtime not configured")
    def test_workbook_reopens_with_four_sheets_numeric_fields_and_editable_queue(self):
        _, report, _ = self.report(outcomes=[self.finding("UNCERTAIN")])
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "results.xlsx"
            export(output, report)
            with output.open("rb") as stream:
                workbook = load_workbook(stream, data_only=False)
                try:
                    self.assertEqual(list(HEADERS), workbook.sheetnames)
                    for name, headers in HEADERS.items():
                        sheet = workbook[name]
                        self.assertEqual(headers, [cell.value for cell in sheet[3][:len(headers)]])
                        self.assertEqual("A4", sheet.freeze_panes)
                        self.assertTrue(next(iter(sheet.tables.values())).autoFilter)
                    results = workbook["Evaluation Results"]
                    self.assertEqual(1, results["I4"].value)
                    self.assertEqual(0.5, results["Q4"].value)
                    self.assertIn("%", results["Q4"].number_format)
                    self.assertEqual("Yes", results["W4"].value)
                    self.assertNotIn("Semantic Execution Status", HEADERS["Evaluation Results"])
                    self.assertIsNone(workbook["Human Review Queue"]["L4"].value)
                    self.assertFalse(workbook["Human Review Queue"].protection.sheet)
                    self.assertIsNone(workbook["Risk Findings"]["A4"].value)
                finally:
                    workbook.close()
