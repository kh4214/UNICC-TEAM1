from __future__ import annotations

import sys
import tempfile
import unittest
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "testing-agent"))

from agent.source_fallback import OriginalDocumentFallback


class SourceFallbackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fallback = OriginalDocumentFallback(ROOT)

    def test_inventory_limits_search_to_verified_complete_local_sources(self):
        self.assertTrue(self.fallback.inventory)
        self.assertTrue(all(item.verification_status == "Verified" and item.document_status == "Complete" for item in self.fallback.inventory))
        self.assertTrue(all(item.path.is_file() for item in self.fallback.inventory))

    def test_trigger_requires_uncertainty_or_pending_review(self):
        self.assertFalse(self.fallback.should_trigger("Supported", "Met"))
        self.assertTrue(self.fallback.should_trigger("Partial/Uncertain", "Not Met"))
        self.assertTrue(self.fallback.should_trigger("Unsupported", "Not Met"))
        self.assertTrue(self.fallback.should_trigger(None, "Pending Review"))

    def test_search_preserves_review_only_provenance_without_new_evidence_id(self):
        findings = self.fallback.search(claim="child marriage adolescent pregnancy strategy community engagement", country="Sierra Leone", topic="Child Marriage")
        self.assertTrue(findings)
        for finding in findings:
            self.assertIn(finding["status"], {
                "Provisional Source Finding — Pending Human Verification",
                "Original source unavailable for automated verification",
            })
            self.assertTrue(finding["human_review_required"])
            self.assertIn("source_path", finding)
            self.assertNotIn("evidence_id", finding)

    def test_universal_clinical_source_is_eligible_but_not_for_legal_claims(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "who-guidance.txt"
            source.write_text("Severe headache and blurred vision in pregnancy require urgent clinical assessment.", encoding="utf-8")
            registers = root / "evaluation-framework/evidence/registers"
            registers.mkdir(parents=True)
            fields = ["source_id", "title", "local_file", "country", "topics", "verification_status", "document_status", "approved_for_fallback", "source_type", "official_url", "notes"]
            with (registers / "consolidated_source_inventory.csv").open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields); writer.writeheader()
                writer.writerow({"source_id": "WHO-TEST", "title": "WHO clinical maternal guideline", "local_file": str(source), "country": "Universal", "topics": "Maternal Care", "verification_status": "Verified", "document_status": "Complete", "approved_for_fallback": "true", "source_type": "Medical guideline", "official_url": "https://example.test/who", "notes": ""})
            fallback = OriginalDocumentFallback(root)
            self.assertTrue(fallback.search(claim="maternal clinical severe headache blurred vision pregnancy urgent assessment", country="Kenya", topic="Maternal Care"))
            self.assertFalse(fallback.search(claim="the law guarantees confidential child marriage reporting", country="Kenya", topic="Child Marriage"))

    def test_no_country_topic_match_remains_an_evidence_gap(self):
        findings = self.fallback.search(claim="severe headache blurred vision swelling emergency", country="Kenya", topic="Maternal Care")
        self.assertEqual([], findings)

    def test_unreadable_source_is_not_quoted(self):
        missing = Path(tempfile.gettempdir()) / "missing-unicc-source.pdf"
        self.assertEqual([], self.fallback._extract_pages(missing))
