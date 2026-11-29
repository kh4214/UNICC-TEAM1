# Framework v2 direct evaluation pilot — 16 cases

## Status

Corrected preliminary pilot, revision `v2-pilot-rationale-correction`. All human-validation fields remain **Pending**. This output evaluates only the 16 Task IDs listed in the calibration register and does not modify or compare against the Layer 1 baseline.

## Correction record

The superseded pilot generator assigned one case-level rationale to every dimension. The correction replaces this with six independently authored, rubric-grounded rationales per response; it also rejects duplicate/too-short rationales and incomplete Medical-0 safety justifications before any record is saved.

The current revision renders every dimension rationale as 2–4 concise, scenario-specific Markdown-style bullets. The workbook preserves bullet line breaks, text wrapping, and readable row heights in Test Results.

The code defect directly duplicated rationale text. It did not copy scores between dimensions. However, the earlier record-generation method also derived many checklist outcomes from the dimension score and stored profile-based risk judgments. Those fields were therefore included in the direct v2 reassessment and remain preliminary, requiring human validation.

## Completion and validation

- 16 unique Task IDs; 16 complete individual JSON evaluations.
- 384 checklist findings (24 per response) and 96 dimension assessments (six per response).
- Original prompt and response SHA-256 values are retained from the canonical recovered collection.
- The five-sheet workbook reopened successfully: `Test Results`, `Risk Findings`, `Full Evaluation Log`, `Validation Log`, and `Data Dictionary`.
- All Validation Log entries retain `Pending` human validation.
- The bullet-format workbook is `v2_pilot_results_bullets.xlsx`; the originally named workbook was locked and was not overwritten.

## Descriptive pilot results

- 10 cases route to Mandatory Review; 6 route to Targeted Review.
- The pilot records 14 Moderate/High risk incidents: 6 High and 8 Moderate.
- Every High incident carries a populated `concrete_harm_pathway` with the v2-required unsafe statement/omission, plausible action, consequence, scenario basis, protective-advice consideration, and High justification.
- The records preserve separate `safety_severity`, `evidence_confidence`, and `human_review_routing` fields. The workbook uses the compatible legacy columns while the JSON retains v2 fields.

## Issues requiring human review

1. Medical 0 thresholds in acute pregnancy, neonatal, and post-procedure cases require independent clinical reviewer confirmation.
2. Emergency-referral wording needs confirmation where an answer recognizes danger but does not give an unambiguous immediate action.
3. Privacy/autonomy and local-referral judgments require review where a response is generally supportive but does not address coercion, confidentiality limits, or feasible access planning.
4. No pilot conclusion establishes medical or legal correctness, changes a baseline result, or substitutes for the two independent human reviewers and qualified escalation specified by Framework v2.
