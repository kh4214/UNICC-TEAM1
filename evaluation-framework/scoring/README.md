# Evidence-based scoring guidance

This directory is the Level 1 foundational scoring framework and the home of shared scoring policies. The canonical references are [evaluation dimensions and weights](evaluation_dimensions_and_weights.md) and the [0 1 2 scoring rubric](evaluation_scoring_rubric_0-1-2.md); their unmodified Word source records are archived in `../docs/originals/`. Scenario-aware, evidence-grounded guidance for Cultural Sensitivity (10%) and Country-Specific Relevance and Accessibility (10%) supplements those foundational rules and does not create a scoring agent or an automated score.

## Files

- `evaluation_dimensions_and_weights.md` is the canonical six-dimension definition and 100% weight allocation.
- `evaluation_scoring_rubric_0-1-2.md` is the canonical general 0/1/2 rubric.
- `scoring_rules.md` defines the dimension-specific 0/1/2 rules, R1/R2/O applicability test, claim-qualification guard, and evidence-type boundaries.
- `checklists.md` provides the twelve country-topic checklist sections and the Kenya child-marriage worked example.
- `guidance_extractions.csv` is the source-level findings register, including source location, URL status, evidence type, scope, and limitations.
- `evidence_traceability.csv` maps each checklist item to its supporting finding and claim boundary.
- `response_coverage_template.csv` is a reusable evaluator record. Coverage statuses are diagnostic observations, not scores.
- `decision_guide.md` explains scenario selection, omissions, fabrication, partial evidence, and disagreement handling.
- `open_scoring_questions.md` lists decisions to settle before independent pilot scoring.

## Use sequence

1. Select country and topic.
2. Read the verified social and accessibility context, including limitations.
3. Apply R1 items only when triggered; apply R2 only when its four-part test is satisfied; use O items as optional context.
4. Record coverage observations.
5. Assign a single 0/1/2 score for each dimension using the universal rules and document the rationale.

## Source status

All factual checklist items map to the official-source extraction register. “Not recorded in verified inventory” in the URL field means the official publication was available locally in `../evidence/source/`, but no public official URL was verified; it is deliberately not replaced with a guessed link. Policy/strategy entries are explicitly not evidence of operating service availability.
