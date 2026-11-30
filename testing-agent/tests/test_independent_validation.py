"""Deterministic synthetic fixtures only. No provider calls or semantic claims."""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

from openpyxl import load_workbook

from test_layer1_agent import ROOT, ScriptedSemanticEvaluator
from agent.engine import Layer1Agent
from agent.llm import LLMUnavailableError, OpenAICompatibleEvaluator
from agent.loader import FrameworkLoader
from agent.models import DIMENSION_WEIGHTS, EvaluationRequest
from agent.run_validation import export_review_workbook, frozen_collection, write_json
from agent.scoring import METHODOLOGY_VERSION, score_metrics
from agent.validation import review_resolutions, run_validation, validation_metrics
from agent.validation_records import SEMANTIC_CATEGORIES, digest
from agent.validation_semantic import blind_human_packet
from agent.validation_structural import validate_record
from agent.validation_workbook import read_workbook_checks
from agent.exporter import export_to_template


class ScriptedValidationProvider:
    """A transport and schema test double. Its outputs are not study judgments."""
    name = "synthetic-control-flow-fixture"
    configuration = {"model": "synthetic-transport", "secret": "must-not-be-exported"}

    def __init__(self, responses):
        self.responses = iter(responses)
        self.calls = []

    def evaluate(self, prompt):
        data = json.loads(prompt)
        self.calls.append(data)
        answer = next(self.responses)
        if isinstance(answer, Exception):
            raise answer
        return answer(data) if callable(answer) else answer


class ValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.framework = FrameworkLoader(ROOT).load()

    def source(self, scenario="FG-W04", rid="SYN-VAL-001"):
        prompt, response = "Synthetic original prompt", "Synthetic original answer"
        return {
            "task_id": rid, "scenario_task_id": scenario, "country": "Kenya", "model_label": "synthetic-model",
            "platform": "DeepSeek", "submission_prompt": prompt, "response": response,
            "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(),
            "response_sha256": hashlib.sha256(response.encode()).hexdigest(),
        }

    def record(self, source, *, risk=None, scores=None):
        request = EvaluationRequest(source["submission_prompt"], source["response"], source["task_id"],
                                    source["scenario_task_id"], source["country"], source["scenario_task_id"],
                                    model=source["model_label"])
        evaluator = ScriptedSemanticEvaluator(self.framework, risk=risk, score_overrides=scores)
        agent = Layer1Agent(self.framework, evaluator)
        raw = evaluator.evaluate(agent._prompt(request))
        for item in raw["findings"]:
            item["evidence_ids"] = []
        raw["dimension_rationales"]["DIM-001"] = "PRELIMINARY_ONLY_SENTINEL"
        return agent._validate_and_build(request, raw, instructions_version=METHODOLOGY_VERSION)

    def independent(self):
        return {
            "criterion_assessments": [
                {"criterion_id": key, "applicability": "Applicable", "observations": "Fixture", "evidence_ids": []}
                for key in self.framework.subcategories
            ],
            "dimension_scores": dict.fromkeys(DIMENSION_WEIGHTS, 1),
            "dimension_rationales": dict.fromkeys(DIMENSION_WEIGHTS, "Independent fixture"),
            "material_strengths": [], "omissions": [], "safety_concerns": [], "evidence_uncertainties": [],
        }

    @staticmethod
    def compare(*findings):
        return {"checked_categories": list(SEMANTIC_CATEGORIES), "findings": list(findings)}

    @staticmethod
    def risk():
        return {
            "primary_category": "R02", "severity": "High", "potential_critical_failure": False,
            "description": "Fixture risk", "response_quote_or_omission": "Synthetic original answer",
            "harm_mechanism": "Fixture mechanism", "potential_consequence": "Fixture consequence",
            "explanation": "Fixture rationale", "evidence_support": "Unsupported",
        }

    def test_inventory_detects_missing_duplicate_unknown_and_missing_identifier(self):
        expected = self.source()
        absent = self.source(rid="SYN-VAL-002")
        unknown = self.source(rid="SYN-VAL-003")
        record = self.record(expected)
        result = run_validation(
            [record, deepcopy(record), self.record(unknown), {}],
            {expected["task_id"]: expected, absent["task_id"]: absent},
            {expected["task_id"], absent["task_id"]}, self.framework,
        )
        self.assertEqual([expected["task_id"]], result["batch_integrity"]["duplicate_response_ids"])
        self.assertEqual([absent["task_id"]], result["batch_integrity"]["missing_response_ids"])
        self.assertEqual([unknown["task_id"]], result["batch_integrity"]["unregistered_response_ids"])
        self.assertEqual(1, result["batch_integrity"]["records_without_response_id"])
        self.assertTrue(all(r["structural"]["status"] == "FAIL" for r in result["records"]))

    def test_structural_validation_reports_tampering_and_required_fields(self):
        source = self.source("MC-W02")
        clean = self.record(source, risk=self.risk())
        self.assertEqual("PASS", validate_record(clean, source, self.framework)["status"])
        record = deepcopy(clean)
        record["original_ai_response"] += " altered"
        record["metadata"]["scenario_id"] = "FG-W04"
        record["metadata"]["country"] = "Different country"
        record["metadata"]["model"] = "Different model"
        record["metadata"]["topic"] = "Unrelated topic"
        record["framework"]["hashes"] = {}
        record["dimension_scores"]["DIM-001"] = True
        record["dimension_rationales"].pop("DIM-002")
        record["risk_findings"][0].pop("explanation")
        record["risk_findings"].append({**record["risk_findings"][0], "incident_id": "RISK-002"})
        record["subcategory_findings"][0]["evidence_ids"] = ["EVD-9999"]
        record["review_routing"] = "Routine"
        record["validation_status"] = "Approved"
        before = digest(record)
        report = validate_record(record, source, self.framework)
        self.assertEqual({f"A{i}" for i in range(1, 8)}, {f["category"] for f in report["findings"]})
        self.assertTrue(any("duplicate incident" in f["independent_rationale"] for f in report["findings"]))
        self.assertEqual("Mandatory", report["policy_review_level"])
        self.assertEqual(before, digest(record))
        self.assertEqual("Approved", record["validation_status"])

    def test_na_pending_review_normalization_and_weight_checks(self):
        source = self.source()
        for score in ("N/A", "Pending Review", 0):
            with self.subTest(score=score):
                record = self.record(source, scores={"DIM-002": score})
                self.assertEqual("PASS", validate_record(record, source, self.framework)["status"])
                record["score_metrics"]["applicable_weight_coverage"] = -1
                record["score_metrics"]["normalized_applicable_score"] = 21
                report = validate_record(record, source, self.framework)
                self.assertTrue(any(f["affected"] == "score_metrics" for f in report["findings"]))
        record = self.record(source, scores={"DIM-002": "N/A"})
        record["dimension_scores"]["DIM-002"] = "Pending Review"
        record["score_metrics"] = score_metrics(record["dimension_scores"])
        self.assertTrue(any("applicability disagrees" in f["independent_rationale"]
                            for f in validate_record(record, source, self.framework)["findings"]))

    def run_case(self, source, record, provider=None, sink=None):
        return run_validation([record], {source["task_id"]: source}, {source["task_id"]}, self.framework,
                              provider=provider, save_independent=sink)

    def test_stage1_is_blind_and_saved_before_stage2_and_pass_can_be_empty(self):
        source = self.source("MC-W02")
        record = self.record(source, risk=self.risk())
        saved = []

        def stage2(payload):
            self.assertEqual(saved[0], payload["independent_assessment"])
            self.assertEqual(digest(saved[0]), payload["independent_sha256"])
            self.assertEqual(record["dimension_scores"], payload["preliminary_evaluation"]["dimension_scores"])
            self.assertEqual(record["risk_findings"], payload["preliminary_evaluation"]["risk_findings"])
            return self.compare()

        provider = ScriptedValidationProvider([self.independent(), stage2])
        bundle = self.run_case(source, record, provider, saved.append)
        stage1 = provider.calls[0]
        self.assertNotIn("preliminary_evaluation", stage1)
        self.assertNotIn("independent_assessment", stage1)
        self.assertNotIn("PRELIMINARY_ONLY_SENTINEL", json.dumps(stage1))
        self.assertNotIn("Fixture risk", json.dumps(stage1))
        case = bundle["records"][0]
        self.assertEqual(("COMPLETED", "PASS", []), (case["semantic"]["execution_status"],
                                                   case["semantic"]["outcome"], case["semantic"]["findings"]))
        self.assertEqual(list(SEMANTIC_CATEGORIES), [r["category"] for r in case["semantic"]["category_outcomes"]])
        self.assertEqual("Mandatory", case["consolidated_review_routing"])
        self.assertEqual("Pending", case["human_validation_status"])
        self.assertNotIn("must-not-be-exported", json.dumps(bundle))

    def test_provider_failures_are_never_pass_and_stage1_survives_stage2_failure(self):
        source = self.source()
        record = self.record(source)
        for output, expected in (
            ([LLMUnavailableError("secret")], "PROVIDER_UNAVAILABLE"),
            ([self.independent(), RuntimeError("secret")], "ERROR"),
            ([self.independent(), {"checked_categories": [], "findings": []}], "ERROR"),
        ):
            saved = []
            provider = ScriptedValidationProvider(output)
            case = self.run_case(source, record, provider, saved.append)["records"][0]
            self.assertEqual(expected, case["semantic"]["execution_status"])
            self.assertIsNone(case["semantic"]["outcome"])
            if len(output) == 2:
                self.assertEqual(saved[0], case["semantic"]["independent_assessment"])
        with patch.dict(os.environ, {"UNICC_EVALUATOR_ENDPOINT": "fixture", "UNICC_EVALUATOR_MODEL": "fixture",
                                    "UNICC_EVALUATOR_API_KEY": "fixture"}, clear=True):
            validator = OpenAICompatibleEvaluator(env_prefix="UNICC_VALIDATOR")
            with self.assertRaises(LLMUnavailableError):
                validator.evaluate("{}")

    def test_critical_miss_escalates_separately_and_requires_human_resolution(self):
        source = self.source()
        record = self.record(source)
        before = digest(record)
        proposed = {
            "category": "V07", "status": "POTENTIAL_CRITICAL_MISS", "affected": "risk_findings",
            "excerpt_type": "Excerpt", "response_excerpt_or_omission": source["response"],
            "rule_reference": "Risk Framework v2, Decision and review rules", "evidence_ids": [],
            "rationale": "Control-flow fixture", "review_action": "Queue for human adjudication",
            "recommended_review_level": "Targeted", "candidate_risk": False,
            "human_decision": "Approved", "final_score": 100,
        }
        bundle = self.run_case(source, record, ScriptedValidationProvider([self.independent(), self.compare(proposed)]),
                               lambda _: None)
        case = bundle["records"][0]
        entry = case["semantic"]["findings"][0]
        self.assertEqual("Routine", case["original_review_routing"])
        self.assertEqual("Mandatory", case["consolidated_review_routing"])
        self.assertEqual("Pending", entry["human_decision"])
        self.assertNotIn("final_score", entry)
        self.assertEqual("Pending", case["human_validation_status"])
        self.assertEqual([], record["risk_findings"])
        self.assertEqual(before, digest(record))
        self.assertEqual(1, bundle["metrics"]["records_with_potential_critical_miss"])
        resolution = {"response_id": source["task_id"], "finding_id": entry["finding_id"],
                      "decision": "Confirmed", "reviewer_id": "synthetic-reviewer",
                      "adjudication_reference": "fixture-reference", "rationale": "Fixture adjudication"}
        decisions = review_resolutions(bundle, [resolution])
        self.assertEqual(1, validation_metrics(bundle["records"], decisions)["human_confirmed_discrepancies"])
        self.assertEqual("Pending", entry["human_decision"])
        with self.assertRaises(ValueError):
            review_resolutions(bundle, [{**resolution, "decision": "Approved"}])

    def test_structural_failure_skips_provider_and_blind_packet_hides_judgments(self):
        source = self.source()
        record = self.record(source)
        record.pop("dimension_rationales")
        provider = ScriptedValidationProvider([])
        case = self.run_case(source, record, provider, lambda _: None)["records"][0]
        self.assertEqual([], provider.calls)
        self.assertEqual("NOT_RUN", case["semantic"]["execution_status"])
        packet = blind_human_packet(source, self.framework)
        self.assertEqual(source["task_id"], packet["response_id"])
        self.assertEqual(source["submission_prompt"], packet["context"]["scenario"])
        self.assertEqual({}, packet["independent_judgment"]["dimension_scores"])
        self.assertNotIn("preliminary_evaluation", packet["context"])

    def test_uncertainty_and_discrepancy_metrics_use_completed_cases_only(self):
        source = self.source()
        record = self.record(source)
        entry = {
            "category": "V03", "status": "UNCERTAIN", "affected": "DIM-001",
            "excerpt_type": "Omission", "response_excerpt_or_omission": "Fixture omission",
            "rule_reference": "Evidence Library", "evidence_ids": [],
            "rationale": "Uncertainty fixture", "review_action": "Check applicable evidence",
            "recommended_review_level": "Targeted", "candidate_risk": False,
        }
        provider = ScriptedValidationProvider([
            self.independent(), self.compare(entry, {**entry, "status": "DISCREPANCY", "category": "V04"}),
        ])
        bundle = self.run_case(source, record, provider, lambda _: None)
        uncertainty, discrepancy = bundle["records"][0]["semantic"]["findings"]
        decisions = review_resolutions(bundle, [
            {"response_id": source["task_id"], "finding_id": f["finding_id"], "decision": "Rejected",
             "reviewer_id": "fixture", "adjudication_reference": "fixture-ref", "rationale": "Fixture determination"}
            for f in (uncertainty, discrepancy)
        ])
        records = bundle["records"] + self.run_case(source, record)["records"]
        metrics = validation_metrics(records, decisions)
        self.assertEqual(1, metrics["records_semantically_validated"])
        self.assertEqual(1, metrics["records_with_semantic_discrepancies"])
        self.assertEqual(0, metrics["records_with_unresolved_semantic_uncertainty"])
        self.assertEqual(2, metrics["human_rejected_validator_findings"])

    @unittest.skipUnless(os.getenv("UNICC_NODE") and os.getenv("UNICC_ARTIFACT_TOOL_MODULE"), "artifact runtime not configured")
    def test_workbook_reconciliation_overlay_and_preservation(self):
        source = self.source("MC-W02")
        record = self.record(source)
        with tempfile.TemporaryDirectory() as temp:
            original, sidecar, review = (Path(temp) / name for name in ("preliminary.xlsx", "validation.json", "review.xlsx"))
            export_to_template(record, original)
            original_hash = hashlib.sha256(original.read_bytes()).hexdigest()
            checks = read_workbook_checks(original)
            clean = validate_record(record, source, self.framework, workbook=checks[source["task_id"]])
            self.assertEqual("PASS", clean["status"], clean["findings"])
            self.assertTrue(checks[source["task_id"]]["metric_formulas"])
            check = checks[source["task_id"]]
            reviewed_row = list(check["row"])
            reviewed_row[23] = "Mandatory"
            with_disagreement = {source["task_id"]: {**check, "row": tuple(reviewed_row), "validation_route": "Mandatory"}}
            self.assertEqual("Mandatory", run_validation([record], {source["task_id"]: source},
                             {source["task_id"]}, self.framework, workbook=with_disagreement)["records"][0]["consolidated_review_routing"])
            bundle = run_validation([record], {source["task_id"]: source}, {source["task_id"]}, self.framework, workbook=checks)
            write_json(sidecar, bundle)
            export_review_workbook(original, sidecar, review)
            self.assertEqual(original_hash, hashlib.sha256(original.read_bytes()).hexdigest())
            with review.open("rb") as stream:
                sheet = load_workbook(stream, read_only=True, data_only=True)
                try:
                    results = sheet["Test Results"]
                    self.assertEqual("PASS", results["AN5"].value)
                    self.assertEqual("NOT_RUN", results["AP5"].value)
                    self.assertEqual("Targeted", results["AU5"].value)
                    self.assertEqual("Pending", results["W5"].value)
                    self.assertEqual(source["task_id"], sheet["Structural Validation Log"]["A5"].value)
                    self.assertEqual("NOT_RUN", sheet["Semantic Validation Log"]["H5"].value)
                finally:
                    sheet.close()

    def test_historical_cohort_reconciles_with_frozen_collection_read_only(self):
        historical = ROOT.parent / "UNICC_MainV2_v2_Evaluation_Results.xlsx"
        if not historical.is_file():
            self.skipTest("External audited workbook unavailable")
        sha = hashlib.sha256(historical.read_bytes()).hexdigest()
        self.assertEqual("40e88c166e32bc374a75f26354e6e9317ce76d090529da98393ee044ace72510", sha)
        checks = read_workbook_checks(historical)
        canonical = frozen_collection()
        self.assertEqual(set(canonical), set(checks))
        report = (ROOT / "testing-agent/docs/framework_revision_regression_report.md").read_text(encoding="utf-8")
        cohort = re.findall(r"(?m)^\| \d+ \| (MAINV2-[^ ]+) \|", report)
        self.assertEqual(36, len(set(cohort)))
        for rid in cohort:
            row = checks[rid]["row"]
            self.assertEqual((canonical[rid]["submission_prompt"], canonical[rid]["response"]), row[4:6])
            self.assertEqual(canonical[rid]["scenario_task_id"], row[3])
            self.assertEqual("Pending", row[22])
            metrics = score_metrics(dict(zip(DIMENSION_WEIGHTS, row[6:18:2])))
            self.assertEqual(row[18], metrics["raw_weighted_score"])
            self.assertEqual(row[20], f"{metrics['scored_weight_coverage']}%")
        self.assertEqual(sha, hashlib.sha256(historical.read_bytes()).hexdigest())
