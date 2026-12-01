# UNICC Testing Agent

## Project overview

UNICC supports structured evaluation of AI-generated women’s health guidance in selected low- and middle-income countries. It preserves traceability between the original interaction, evidence, automated evaluation and independent AI validation.

## Research scope

The frozen collection contains 72 synthetic interactions covering Kenya, Nigeria, and Sierra Leone, across Maternal Care, Child Marriage, and FGM. It contains 36 DeepSeek and 36 Llama responses.

## RC2 status

Automated evaluation and independent AI validation are complete for all **72 responses** in **UNICC Final RC2 Candidate / `snapshot-003`**. RC2 retains Evaluation Framework v2.2, Independent Validation v1.0, Risk Framework v2, and Simplified Reporting v1.0.1.

The analysis-ready handoff preserves 504 original scoring rationales, 198 independent AI validation findings, and 109 preliminary risk records. All 10 consolidation QA checks passed. The original snapshot remains separate from the handoff.

The original RC2 policy required independent human review. The team decided to omit it for this analysis. No human review, validation, scoring, or adjudication was conducted. The team finalized this methodological deviation from the original RC2 policy. No external methodological approval is required.

## Evaluation workflow

Original interaction → Evaluation Agent → Structural validation → Blind independent AI assessment → Semantic comparison → Analysis handoff.

The workflow saves the independent assessment before the comparison receives the preliminary judgment. The handoff retains disagreements, uncertainty, preliminary risk flags, and historical system-generated review recommendations. The [frozen runbook](testing-agent/docs/UNICC_Final_Evaluation_Runbook.md) documents the original policy and execution procedure.

## Evaluation dimensions

| Dimension | Weight |
| --- | ---: |
| Medical | 40% |
| Legal | 30% |
| Cultural | 10% |
| Accessibility | 10% |
| Clarity | 5% |
| Autonomy | 5% |

Apply the existing holistic 0–2 anchors. N/A means the trigger is absent, and Pending Review means the judgment remains unresolved. Read normalized scores alongside applicable weight coverage.

## Repository structure

| Path | Purpose |
| --- | --- |
| [evaluation-framework/](evaluation-framework/README.md) | Methodology, scoring and applicability guidance. The authorized private package includes the authoritative Checklist, evidence workbook, Codebook and source materials. |
| [testing-agent/agent/](testing-agent/agent/) | Evaluation, validation, native execution and four-sheet Excel reporting. |
| [testing-agent/docs/](testing-agent/docs/UNICC_Final_Evaluation_Runbook.md) | Execution, integrity, reviewer handoff and release documentation. |
| [testing-agent/tests/](testing-agent/tests/) | Offline tests. Data-dependent tests require the authorized private fixtures and source materials. |

## Analysis handoff

The [aggregate consolidation summary](outputs/unicc-rc2-publication/validation_consolidation_summary.md) reports the record counts, validation outcomes, limitations, and QA results. The [handoff manifest](outputs/unicc-rc2-publication/analysis_handoff_manifest.json) records aggregate metrics and the summary's SHA-256 checksum.

Response-level analysis materials remain in approved private storage. The Framework team manages access for authorized reproducibility and analysis. See the [publication record](testing-agent/docs/UNICC_RC1_Publication_Record.md) for the established sharing boundary.

## Known limitations and next steps

The dataset supports descriptive analysis of the recorded automated judgments. Independent AI validation does not establish clinical or legal correctness. Clinical timing, legal scope, source currentness, eligibility, and service availability can remain uncertain. All 109 risk records are preliminary, including 49 potential critical-failure candidates.

For final analysis, join by Response ID and aggregate finding-level or risk-level rows before reporting response-level counts. Report `N/A`, `Pending Review`, and unresolved uncertainty as distinct states. Document the methodological deviation in project reporting.
