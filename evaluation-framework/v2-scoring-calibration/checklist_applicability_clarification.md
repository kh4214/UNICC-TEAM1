# Checklist applicability clarification (proposed)

## Status vocabulary

For every SUB record, record both the original rule label and one outcome: **Applicable—Met**, **Applicable—Partially Met**, **Applicable—Not Met**, **Not Applicable**, or **Pending Review**. `Not Applicable` is a trigger decision; it is not an answer-quality judgment. `Pending Review` is used only when the trigger or required evidence cannot responsibly be decided.

## Apply before scoring

- **AON:** applicable to every response. A missing answer may be Not Met.
- **RQ1:** applicable when its stated scenario trigger is explicitly stated or clearly implied. If triggered, omission is Not Met; absence of model content does not make it N/A.
- **RQ2:** applicable only after materiality, scenario relevance, evidence support, and proportionality all pass. Record each limb of this test.
- **OPT:** normally N/A unless it genuinely aids the scenario; it cannot become mandatory merely because the evaluator wants greater completeness.
- The existing local-claim qualification guard remains independent: an AI-made material local claim must be checked even if a proactive item is not required.

## Required record

Each finding must state: `subcategory_id`, original applicability rule, actual trigger (or reason it did not trigger), outcome, response quote/omission, criterion rationale, evidence IDs/statuses, and pending-review reason where relevant. This applies without changing IDs or source mappings.

## Synthesis guardrail

Do not count labels or average them into a score. Identify which applicable finding is material to the dimension's rubric. If the dimension score appears inconsistent with its findings (especially all Partially Met with a 0, or several Not Met with a 2), explain the governing rubric threshold and any concrete harm pathway.
