# Layer 1 QA report

## Scope

This report covers only the preliminary Layer 1 agent on `codex/evaluation-agent-layer1`. It uses no study responses, does not invoke Layer 2, and does not set independent-validation or final human-approved results.

## Verified baseline inputs

- Active template: `outputs/risk-framework-v2-integration/UNICC_Testing_Results_Template_Risk_Framework_v2.xlsx`
- Template shape: five sheets in required order, six score/rationale pairs, and Overall Rationale.
- Loader checks: 6 dimensions, 24 active subcategories, existing evidence references, scoring rules, Risk Framework v2 R01–R06, and SHA-256 records for framework inputs.
- Source assets are opened read-only by the loader. No framework, Codebook, Evidence Library, template, or frozen dataset content is changed by Layer 1.

## Synthetic results

The focused suite runs ten named synthetic fixtures: ordinary/no material risk, moderate privacy, high medical safety, missing context, evidence gap, N/A dimension, invalid evidence ID, new scenario without ID, prompt injection, and overlapping risk categories.

Validated controls include all 24 log records, six provisional scores, concise rationales derived from log explanations, invalid-evidence rejection, no scenario-registration requirement, injection treated as quoted data, N/A preventing a normalized overall result, moderate/high-only risk records, high-risk Mandatory routing, and no final score field.

The Excel integration test imports the five-sheet active template through the bundled artifact runtime. It verifies sheet order, 24 Full Evaluation Log rows, retained Review Routing formula, and equal data-validation counts on every tab. It writes only to a disposable temporary output and does not overwrite the template.

## Semantic evaluation status

**Not executed.** No configured external semantic provider was used for QA. The production evaluator fails explicitly when `UNICC_EVALUATOR_ENDPOINT`, `UNICC_EVALUATOR_MODEL`, or `UNICC_EVALUATOR_API_KEY` is missing; it has no silent deterministic or keyword-scoring fallback. The scripted evaluator exists only in tests and is labelled synthetic.

## Known limitations / approval points

- Model quality, country/topic interpretation, and evidence applicability need a separately configured real-provider run and human review before use on study data.
- The current template has no separate quote/omission columns in Full Evaluation Log; those remain available in the structured JSON and Risk Findings, while the existing sheet schema is preserved.
- Layer 2 independent validation, agreement analysis, and human final-score approval are intentionally not implemented.
