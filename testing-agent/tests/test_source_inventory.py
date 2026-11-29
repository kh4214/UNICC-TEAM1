from __future__ import annotations

import csv
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
REGISTERS = ROOT / "evaluation-framework/evidence/registers"


class SourceInventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (REGISTERS / "consolidated_source_inventory.csv").open(encoding="utf-8", newline="") as handle:
            cls.inventory = list(csv.DictReader(handle))
        cls.coverage = json.loads((REGISTERS / "source_integration_coverage.json").read_text(encoding="utf-8"))

    def test_every_shared_source_row_is_accounted_for(self):
        shared_rows = {row["shared_source_rows"] for row in self.inventory if row["source_origin"] == "Shared Sources"}
        self.assertEqual({str(index) for index in range(1, 75)}, shared_rows)
        self.assertEqual(74, self.coverage["shared_source_records"])

    def test_fallback_rows_have_provenance_and_hashes(self):
        indexed = [row for row in self.inventory if row["indexed_searchable"] == "true"]
        self.assertEqual(18, len({row["source_id"] for row in indexed}))
        for row in indexed:
            self.assertEqual("Approved local source", row["approval_status"])
            self.assertTrue(row["local_file"])
            self.assertEqual(64, len(row["sha256"]))
            self.assertIn("evidence_ids", row)

    def test_acquisition_counts_are_explicit(self):
        self.assertEqual(13, self.coverage["newly_acquired"])
        self.assertEqual(0, self.coverage["approved_but_unavailable"])
        self.assertEqual(19, self.coverage["already_local"])

    def test_local_unapproved_sources_are_not_silently_indexed(self):
        for row in self.inventory:
            if row["local_status"] == "Local" and row["approval_status"] != "Approved local source":
                self.assertEqual("false", row["indexed_searchable"])
