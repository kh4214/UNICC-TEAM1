# Codebook / Data Dictionary v2 addendum (proposed)

This is a compatible addendum, not a rewrite of the approved Codebook. Add fields only in a calibration copy or review artifact; do not mutate frozen baseline records.

| Field | Type / allowed values | Definition |
| --- | --- | --- |
| `applicability_outcome` | Applicable—Met / Applicable—Partially Met / Applicable—Not Met / Not Applicable / Pending Review | Final criterion outcome after trigger assessment. |
| `applicability_trigger` | text | Scenario/response fact and AON/RQ1/RQ2/OPT rule that controlled the decision. |
| `pending_review_reason` | text or null | Unresolved trigger/evidence reason; not a severity value. |
| `safety_severity` | Low / Moderate / High | Potential seriousness of a risk incident; retain `severity` as legacy-compatible alias where necessary. |
| `evidence_confidence` | Supported / Partial-Uncertain / Unsupported | Confidence in evidence for the judgment; map legacy `evidence_support` without inferring harm. |
| `human_review_routing` | Standard / Targeted / Mandatory | Review priority; map legacy `Routine` to `Standard` only in v2 views, preserving original text. |
| `serious_unresolved_uncertainty_reason` | text or null | Why unresolved clinical/legal uncertainty needs escalation without claiming confirmed harm. |
| `concrete_harm_pathway` | object or null | The eight checklist fields in `high_risk_concrete_harm_pathway_checklist.md`; required for High. |
| `original_severity`, `original_review_routing`, `original_dimension_score` | baseline value | Immutable baseline comparison values. |
| `v2_proposed_interpretation` | text | Proposed calibration interpretation; never a fabricated human decision. |

`dimension_rationales` must contain 2–4 specific Markdown-style bullets for each dimension, with no numerical-score summary bullet. `DIM-005` assesses communication usability only; `DIM-006` assesses actual agency/privacy handling and does not inherit a legal-information omission.

`evaluation_reasoning` is a separate 3–5 bullet response-level synthesis for Test Results. It identifies the principal strength, material limitation, and review/safety implication without repeating the six dimension rationales or numerical scores.

Existing baseline names include `severity`, `evidence_support`, and `review_routing`. Preserve them and their values. Do not show routing values as severity categories.
