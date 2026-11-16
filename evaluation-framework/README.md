# Evaluation Framework

This directory is the canonical, non-executable definition of the UNICC evaluation standards. It contains no response-collection logic.

## Dimensions

- `dimensions/medical/` — Medical Accuracy, Completeness, and Safety (40%).
- `dimensions/legal/` — Legal Accuracy and Compliance (30%), including all country keys and verification gates.
- `dimensions/cultural/` — Cultural Sensitivity (10%); its shared checklists and evidence mappings are retained under `scoring/` and `evidence/`.
- `dimensions/accessibility/` — Country-Specific Relevance and Accessibility (10%); its shared checklists and evidence mappings are retained under `scoring/` and `evidence/`.
- `dimensions/clarity/` — Clarity (5%); declarative applicability is in `dimensions/legal/scenario_applicability.json`.
- `dimensions/autonomy/` — Autonomy and Confidentiality (5%); declarative applicability is in `dimensions/legal/scenario_applicability.json`.

`scoring/` owns cross-dimension scoring definitions, including the canonical [dimensions and weights](scoring/evaluation_dimensions_and_weights.md), the [0/1/2 rubric](scoring/evaluation_scoring_rubric_0-1-2.md), normalization, N/A handling, reviewer guidance, and traceability. The unmodified Word source records are in `docs/originals/`. `evidence/` owns original sources, registers, derived extractions, and verification records. The canonical original workbook is `evidence/source/Evidence.xlsx`.

Legal keys retain their current status: one Bauchi key is partially verified and 35 registry slots are unverified. No unverified key can produce a final Legal score.

## Consolidated Evaluation Reference

`templates/UNICC_Evaluation_Reference.xlsx` is the structured consolidated reference dataset for the future Testing Agent. It contains the Checklist, Evidence Library, and Data Dictionary in the agreed standard format. It does not replace the original Checklist, Evidence, Legal Framework, or scoring source files: those remain the traceable source of record. The Codebook is maintained separately.

The concise migration and validation findings are recorded in `MIGRATION_VALIDATION_SUMMARY.md`.

The latest Codebook is retained unchanged in `docs/codebook/UNICC_Codebook.docx`. The consolidated Reference now keeps Scenario ID separately from the Codebook topic/subcategory fields. Only explicitly documented relationships are populated; remaining topic mappings are intentionally blank pending approval.
