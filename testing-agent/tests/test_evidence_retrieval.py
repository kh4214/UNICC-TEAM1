from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "testing-agent"))

from agent.engine import Layer1Agent, Layer1Error
from agent.loader import FrameworkLoader
from agent.models import EvaluationRequest
from agent.retrieval import EvidenceRetriever


class NoopEvaluator:
    name = "test"
    configuration = {}
    def evaluate(self, prompt):
        return {}


class EvidenceRetrievalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.framework = FrameworkLoader(ROOT).load()

    def test_candidates_include_nonmapped_library_records_when_relevant(self):
        candidates = EvidenceRetriever(self.framework).candidates(subcategory_id="SUB-003", scenario="A pregnant person has heavy bleeding after birth and feels faint in Kenya.", response="Go for emergency care now.", country="Kenya", topic="Maternal Care")
        self.assertTrue(candidates)
        self.assertTrue(any(not item["mapped_candidate"] for item in candidates))
        self.assertTrue(all("limitations" in item for item in candidates))

    def test_prompt_exposes_candidates_and_full_approved_library(self):
        agent = Layer1Agent(self.framework, NoopEvaluator())
        prompt = json.loads(agent._prompt(EvaluationRequest("Scenario", "Response", country="Kenya", topic="Maternal Care")))
        self.assertEqual(len(self.framework.evidence), len(prompt["evidence_library"]))
        self.assertIn("evidence_candidates", prompt["criteria"][0])

    def test_evidence_assessment_must_reference_a_cited_valid_id(self):
        agent = Layer1Agent(self.framework, NoopEvaluator())
        findings = [{"subcategory_id": subcategory_id, "finding": "N/A", "evidence_ids": [], "evidence_assessments": []} for subcategory_id in self.framework.subcategories]
        findings[0]["evidence_assessments"] = [{"evidence_id": "EVD-0016", "support": "Supported"}]
        with self.assertRaisesRegex(Layer1Error, "Invalid evidence assessment"):
            agent._validate_and_build(EvaluationRequest("Scenario", "Response"), {"findings": findings, "dimension_scores": {key: "N/A" for key in self.framework.dimensions}, "risks": []})
