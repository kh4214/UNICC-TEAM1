# Final Evaluation Framework

This directory contains the finalized, non-executable evaluation standard.

Project status: **Evaluation Framework Finalized — Capture Agent Retired — Repository Reorganized — Testing Agent Development Pending.** The Framework does not collect responses; local LLM response extraction is handled by Python utilities under `../testing-agent/scripts/`.

- `UNICC_Evaluation_Reference_Official_Sources_Verified.xlsx` is the sole authoritative Evaluation Reference. It preserves 24 Subcategories, 6 Dimensions, 75 Evidence Library records, 97 Checklist-Evidence Map relationships, and four linked worksheets.
- `scoring/` contains the current 0/1/2 Dimension-level methodology, weights, applicability rules, N/A treatment, and decision guide.
- `evidence/` contains current processed registers, extractions, and verification/traceability resources. Original PDFs and source workbooks are in `../sources/original-evidence/`.
- `docs/` contains the current Codebook and essential framework documentation.
- The [proposed consequence-based risk and human review amendment](docs/risk_classification_and_human_review_amendment.md) defines the category names and review priorities used in the revised RC2 workbook copies.

The completed EVD-0070–EVD-0075 mapping decisions are preserved in the workbook: EVD-0070–EVD-0073 are Supporting Context; EVD-0074–EVD-0075 are Background Only. EVD-0052 remains unchanged with its Human Review flag.
