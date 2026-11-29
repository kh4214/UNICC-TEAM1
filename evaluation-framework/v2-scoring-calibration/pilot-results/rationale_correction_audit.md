# v2 pilot rationale correction audit

## Defect

The first pilot generator serialized `dimension_rationales` with one case-level string for all six dimension keys. The workbook exporter correctly displayed the six supplied fields; it was not the cause.

## Scope assessment

- **Dimension rationales:** directly defective. Every row repeated one case-level rationale across Medical, Legal, Cultural, Accessibility, Clarity, and Autonomy.
- **Dimension scores:** not duplicated by that assignment. Their provenance was nevertheless insufficiently transparent, so they were reassessed with the corrected direct-v2 rationale set.
- **Checklist findings:** their old status calculation was mechanically tied to dimension scores. They were in scope for reassessment and remain preliminary pending human validation.
- **Risk judgments:** not duplicated by the rationale assignment, but they required the same v2-only review for pathway, severity, evidence confidence, and routing separation.

## Remediation

1. Replaced the one-string comprehension with an explicit six-rationale semantic record per task.
2. Added `validate_record`, which fails a record with missing, too-short, or duplicate dimension rationales.
3. Added a required seven-field Medical-0 justification check.
4. Added regression tests for duplicate rationales and incomplete Medical-0 justification.
5. Added `revision_history` to each corrected pilot JSON record. The canonical 72-response dataset and its workbook were not changed.
6. Re-exported and reopened `v2_pilot_results_corrected.xlsx`. The original workbook could not be replaced because Windows reported it locked.

## Verification

The corrected workbook has the five required sheets, 16 Test Results rows, and six distinct dimension-rationale cells in every result row. Human validation remains Pending.
