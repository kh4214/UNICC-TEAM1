# UNICC Testing Agent

## Project overview

UNICC supports structured evaluation of AI-generated women’s health guidance in selected low- and middle-income countries. It preserves the original interaction, evidence, rationale and review history so that independent reviewers can reach traceable decisions.

## Research scope

The frozen collection contains 72 synthetic interactions covering Kenya, Nigeria, and Sierra Leone, across Maternal Care, Child Marriage, and FGM. It contains 36 DeepSeek and 36 Llama responses.

## Final release

**UNICC Final RC1** freezes Evaluation Framework v2.2, Independent Validation v1.0, Risk Framework v2, Simplified Reporting v1.0.1, and the native Codex workflow. The [release manifest](testing-agent/docs/UNICC_Final_Release_Manifest.json) records 89 verified payload files, a 75-entry Evidence Library, and 72 canonical Response IDs. The payload commit is `b5a0d99` and the manifest commit is `b3ddb2c`. The RC1 archive passed offline verification and the full local suite passed 87 tests.

The technical freeze covers reproducible inputs and workflow checks. Clinical validation and formal approval of research judgments require independent human review.

## Evaluation workflow

Original interaction → Evaluation Agent → Structural validation → Blind independent assessment → Semantic comparison → Human review → Adjudicated results.

The independent assessment is saved before comparison receives the preliminary judgment. All responses receive human review under the established policy. Designated double scoring takes place independently before disclosure. Preliminary judgments, unresolved safety flags, and authorized adjudications retain separate records.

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

The GitHub publication is a code and documentation view. Obtain the unchanged **UNICC_Final_RC1.zip** privately from the Framework team. It contains the frozen canonical inputs, evidence, checklists and templates needed to execute. The team retains historical evaluations and local semantic logs separately. See the [publication record](testing-agent/docs/UNICC_RC1_Publication_Record.md) for the publication boundary and archive checksum.

## Quick start

Extract the approved private RC1 archive and run PowerShell from its root. Set the dependency directory to the bundled runtime approved for your workspace.

```powershell
$runtime = 'C:\path\to\bundled\dependencies'
$python = Join-Path $runtime 'python\python.exe'
$env:PYTHONPATH = 'testing-agent'
$env:UNICC_NODE = Join-Path $runtime 'node\bin\node.exe'
$artifact = Join-Path $runtime 'node\node_modules\@oai\artifact-tool\dist\artifact_tool.mjs'
$env:UNICC_ARTIFACT_TOOL_MODULE = ([uri]$artifact).AbsoluteUri
& $python -m agent.run_final_evaluation --verify
```

Before executing, use the native Codex CLI signed into the approved ChatGPT workspace. Record authorization for all 72 responses, the allowed evidence scope and the approved model IDs using the [runbook](testing-agent/docs/UNICC_Final_Evaluation_Runbook.md). The earlier 16-case authorization covers only that earlier run.

```powershell
codex login status
$approval = 'C:\approved\private\unicc-full-authorization.json'
$run = 'testing-agent/results/local/final-72'
& $python -m agent.run_final_evaluation --execute --authorization $approval --output-dir $run
```

## Team responsibilities

- **Framework team** maintains the frozen system and verifies release integrity.
- **Teammate A** obtains hosted authorization, executes the 72-response evaluation and validation, and hands off the workbook and backend records for review.
- **Teammate B** prepares the research analysis and project deliverables using the adjudicated dataset.

## Documentation

- [Final Team Guide in Markdown](testing-agent/docs/UNICC_Framework_Update_and_Team_Guide.md) and [Word](testing-agent/docs/UNICC_Framework_Update_and_Team_Guide.docx)
- [Execution runbook](testing-agent/docs/UNICC_Final_Evaluation_Runbook.md)
- [Release manifest](testing-agent/docs/UNICC_Final_Release_Manifest.json)
- [Final change log](testing-agent/docs/UNICC_Final_Change_Log.md)

## Known limitations

The revised semantic instructions and output constraints await live verification on authorized final-release checkpoints. Clinical timing, legal scope, source currentness, eligibility and facility capability can remain uncertain. Unresolved safety candidates remain open. Automated validation helps identify issues and cannot adjudicate findings or establish clinical correctness.

## Release status

RC1 is technically frozen. Formal team approval and separate hosted-processing authorization for all 72 cases are pending. The 72-response final-release evaluation has yet to run.
