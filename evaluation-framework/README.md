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

Legal keys follow the [applicability rule approved 2026-11-14](scoring/proposal_legal_applicability_2026-11-14.md):

- **21 verified Legal N/A slots.**
- **15 Legal-required slots:** one Bauchi key that is partially verified, and 14 unverified candidate keys.

No unverified key can produce a final Legal score.
