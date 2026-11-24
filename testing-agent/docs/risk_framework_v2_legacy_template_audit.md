# Risk Framework v2 Template Audit and Field Mapping

## Scope

The original `UNICC_Testing_Results_Template.xlsx` is retained unchanged as the versioned source template. The revised active template is a new artifact that removes reviewer-facing fields and formulas tied to the retired checklist-finding workflow.

## Original workbook inspection

The source workbook contained four visible sheets: `Test Results`, `Checklist Findings`, `Full Evaluation Log`, and `Data Dictionary`. It had 432 formulas in `Test Results`, no formulas in the other sheets, no data-validation lists, no hidden rows or columns, no defined names, and no VBA/macros. The formula-driven status and overall-score fields were replaced because they cannot safely represent the current workflow's N/A, Pending Review, independent-validation, and human-approval states.

## Legacy audit disposition

| Original element | Disposition | Reason |
| --- | --- | --- |
| `Checklist Findings` sheet | Replace | Risk incidents, not a checklist to-do list, are the current reviewer-facing risk view. |
| Visible `Checklist ID` and `Critical Failure ID` columns | Remove from reviewer-facing sheets | Internal traceability belongs in Full Evaluation Log and internal data, not Risk Findings/Test Results. |
| `Prompt ID` | Remove | `Response ID` is the stable record key; Prompt/Scenario metadata remains available without duplicate identifiers. |
| `Active Weight` / formula-driven `Final Score` | Replace | Weight coverage and overall result are human-approved outputs; no template formula may treat unresolved or N/A dimensions as zeros. |
| Legacy Status formula | Replace | Separate evaluation, validation, risk, and human-review statuses are required. |
| `Codebook Version` / `Reference Version` | Retain as `Framework Version` | One explicit, version-pinned framework field is clearer and avoids duplicated metadata. |
| Six score columns | Retain | Current six-dimensional scoring framework requires them. |
| Prompt and Answer | Retain, renamed `Original Prompt` / `Original Response` | Required provenance. |
| Evidence IDs | Retain | Required traceability. |
| Test date | Retain as `Evaluation Date` | Current workflow metadata. |

No hidden sheet, named range, VBA content, or data validation required preservation. The revised workbook introduces bounded validation lists only for current approved workflow values.

## Old-to-new mapping

| Old field | New field / location |
| --- | --- |
| Test ID | Response ID |
| Prompt ID | Removed; Scenario ID and Response ID provide current linkage |
| Answer | Original Response |
| Medical through Autonomy | Six score/rationale pairs in Test Results; dimension rows in Full Evaluation Log |
| Active Weight | Weight Coverage |
| Final Score | Overall Evaluation Result |
| No corresponding field | Overall Rationale, summarizing dimension findings and risk/validation status |
| Status | Evaluation Status |
| Critical Failure | Risk Summary / internal traceability in Full Evaluation Log |
| Human Review | Human Review Status and Review Routing |
| Checklist Findings | Risk Findings |
| Full Evaluation Log checklist result | Applicable Criterion, Applicability Decision, Preliminary Score, Validation Result, Final Human-Approved Score |

## Retained internal identifiers

- `Response ID` links all sheets and original response records.
- `Scenario ID` preserves scenario provenance without requiring a predefined ID for future scenarios.
- `Dimension ID` and `Subcategory ID` are retained only in Full Evaluation Log for reproducibility and evidence traceability.
- `Evidence References` are retained in all audit-relevant sheets.
- Historical Critical Failure IDs may be stored in internal evaluation data, but are not reviewer-facing columns.
