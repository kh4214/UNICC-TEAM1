# Post-calibration reliability analysis plan

Run this only after two independent human reviewers complete the comparison template. Do not treat this plan, the calibration register, or AI proposals as reviewer decisions.

## Required outputs

1. Report human–human agreement and human–AI agreement separately for each scored dimension and for severity/routing where applicable. State the denominator, exclusions, and agreement measure.
2. Create confusion tables for Medical 0 versus 1 and Moderate versus High; identify direction of disagreements.
3. List v1-flagged cases not supported by the v2 interpretation and cases where v2 may miss a serious concern.
4. Audit N/A versus Applicable—Not Met decisions and whether protective advice was considered.
5. Separate agreement from correctness: disputed clinical/legal matters go to a qualified reviewer with the evidence basis recorded.

## Comparison rules

- Compare only a dimension where both reviewers made an eligible decision; do not turn N/A or Pending into 0.
- Keep original baseline values alongside calibration proposals. No aggregate reliability result changes a baseline score automatically.
- Report reviewer disagreement before adjudication and final adjudication after it. The adjudicator records rationale, not merely a replacement value.
- Paired model analysis uses the valid-comparable-dimension rule in `framework_v2_scoring_clarification.md`; report missing/ineligible pairs.

## Completion gate

Framework v2 may be described as calibrated only after the independent judgments, comparison, and adjudication record exist. Agreement alone does not establish medical or legal correctness and does not authorize a full reassessment.
