from __future__ import annotations

import csv
import hashlib
import re
from pathlib import Path

from openpyxl import load_workbook

from .models import DIMENSION_WEIGHTS, Framework
from .scoring import METHODOLOGY_VERSION


class FrameworkLoadError(ValueError):
    pass


class FrameworkLoader:
    """Read the approved framework without ever changing it."""

    def __init__(self, root: Path):
        self.root = Path(root)
        self.reference = self.root / "evaluation-framework/UNICC_Evaluation_Reference_Official_Sources_Verified.xlsx"
        self.codebook = self.root / "evaluation-framework/docs/codebook/UNICC_Codebook.docx"
        self.risk_doc = self.root / "testing-agent/docs/risk_assessment_framework_v2.md"
        self.template = self.root / "outputs/risk-framework-v2-integration/UNICC_Testing_Results_Template_Risk_Framework_v2.xlsx"
        self.scenario_mapping = self.root / "evaluation-framework/scoring/scenario_review_mapping.csv"
        self.scoring_files = [
            self.root / "evaluation-framework/scoring/scoring_rules.md",
            self.root / "evaluation-framework/scoring/evaluation_scoring_rubric_0-1-2.md",
            self.root / "evaluation-framework/scoring/decision_guide.md",
        ]

    @staticmethod
    def _hash(path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    @staticmethod
    def _rows(workbook, sheet_name: str) -> list[dict[str, str]]:
        sheet = workbook[sheet_name]
        rows = list(sheet.iter_rows(values_only=True))
        if not rows:
            raise FrameworkLoadError(f"{sheet_name} is empty")
        headers = [str(value or "").strip() for value in rows[0]]
        return [
            {headers[index]: str(value or "").strip() for index, value in enumerate(row)}
            for row in rows[1:]
            if any(value not in (None, "") for value in row)
        ]

    def load(self) -> Framework:
        for path in (self.reference, self.codebook, self.risk_doc, self.template, *self.scoring_files):
            if not path.is_file():
                raise FrameworkLoadError(f"Required framework component is missing: {path}")
        book = load_workbook(self.reference, read_only=True, data_only=True)
        expected_sheets = {"Checklist", "Evidence Library", "Checklist-Evidence Map", "Data Dictionary"}
        if not expected_sheets.issubset(book.sheetnames):
            raise FrameworkLoadError("Evaluation Reference workbook lacks a required sheet")
        checklist = self._rows(book, "Checklist")
        evidence_rows = self._rows(book, "Evidence Library")
        map_rows = self._rows(book, "Checklist-Evidence Map")
        populated = [row for row in checklist if row.get("Subcategory ID")]
        if len(populated) != 24:
            raise FrameworkLoadError(f"Expected 24 active subcategories; found {len(populated)}")
        dimensions: dict[str, dict[str, str]] = {}
        subs: dict[str, dict[str, str]] = {}
        for row in populated:
            dimension_id, subcategory_id = row["Dimension ID"], row["Subcategory ID"]
            if dimension_id not in DIMENSION_WEIGHTS:
                raise FrameworkLoadError(f"Unknown dimension ID {dimension_id}")
            if subcategory_id in subs:
                raise FrameworkLoadError(f"Duplicate subcategory ID {subcategory_id}")
            dimensions[dimension_id] = {"name": row["Dimension Name"], "weight": str(DIMENSION_WEIGHTS[dimension_id])}
            subs[subcategory_id] = {
                "dimension_id": dimension_id,
                "name": row["Subcategory Name"],
                "content": row["Subcategory Content"],
                "applicability": row["Applicability"],
                "evidence_ids": row["Evidence IDs"],
            }
        evidence = {row["Evidence ID"]: row for row in evidence_rows if row.get("Evidence ID")}
        if not evidence:
            raise FrameworkLoadError("Evidence Library contains no Evidence IDs")
        for row in populated:
            for evidence_id in filter(None, (item.strip() for item in row["Evidence IDs"].split(";"))):
                if evidence_id not in evidence:
                    raise FrameworkLoadError(f"Checklist references missing Evidence ID {evidence_id}")
        for row in map_rows:
            if row.get("Evidence ID") and row["Evidence ID"] not in evidence:
                raise FrameworkLoadError(f"Checklist-Evidence Map references missing Evidence ID {row['Evidence ID']}")
        template = load_workbook(self.template, read_only=True, data_only=False)
        required_template_sheets = ["Test Results", "Risk Findings", "Full Evaluation Log", "Validation Log", "Data Dictionary"]
        if template.sheetnames != required_template_sheets:
            raise FrameworkLoadError("Active results template has unexpected sheet order or names")
        header = [cell.value for cell in next(template["Test Results"].iter_rows(min_row=4, max_row=4))]
        required_headers = {"Medical", "Medical Rationale", "Legal", "Legal Rationale", "Cultural", "Cultural Rationale", "Accessibility", "Accessibility Rationale", "Clarity", "Clarity Rationale", "Autonomy", "Autonomy & Confidentiality Rationale", "Overall Rationale"}
        if not required_headers.issubset(set(header)):
            raise FrameworkLoadError("Active results template is missing score/rationale columns")
        risk_text = self.risk_doc.read_text(encoding="utf-8")
        categories = set(re.findall(r"\| (R0[1-6]) \|", risk_text))
        if categories != {"R01", "R02", "R03", "R04", "R05", "R06"}:
            raise FrameworkLoadError("Risk Framework v2 does not define R01–R06")
        hashes = {"evaluation_reference_sha256": self._hash(self.reference), "codebook_sha256": self._hash(self.codebook), "risk_framework_sha256": self._hash(self.risk_doc), "template_sha256": self._hash(self.template)}
        hashes.update({f"{path.stem}_sha256": self._hash(path) for path in self.scoring_files})
        scenario_mapping = {}
        if not self.scenario_mapping.is_file():
            raise FrameworkLoadError(f"Required scenario review mapping is missing: {self.scenario_mapping}")
        with self.scenario_mapping.open(encoding="utf-8", newline="") as source:
            for entry in csv.DictReader(source):
                key = entry.get("scenario_id")
                if (
                    not key or key in scenario_mapping
                    or not all(entry.get(field) for field in ("trigger", "inherent_exposure", "support", "rationale", "approval_status"))
                    or entry.get("minimum_review_routing") not in {"Routine", "Targeted"}
                    or entry.get("mapping_version") != METHODOLOGY_VERSION
                    or any(
                        ref not in subs and ref not in evidence
                        for ref in entry["support"].split("; ")
                    )
                ):
                    raise FrameworkLoadError(f"Invalid scenario review mapping for {key}")
                scenario_mapping[key] = entry
        hashes["scenario_review_mapping_sha256"] = self._hash(self.scenario_mapping)
        return Framework(
            dimensions=dimensions, subcategories=subs, evidence=evidence, evidence_map=map_rows,
            hashes=hashes,
            template_path=str(self.template), template_sheets=template.sheetnames, risk_categories=categories,
            scenario_review_mapping=scenario_mapping,
        )
