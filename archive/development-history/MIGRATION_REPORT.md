# Repository Reorganization Report

## Scope and preservation

The pre-existing working tree already represented an uncommitted move from the legacy repository root into `evaluation-framework/` and `llm-testing/`. That work was preserved. No files were staged, committed, pushed, deleted as source material, or overwritten with replacement research content.

## Path migration inventory

| Previous location | Canonical location | Classification |
| --- | --- | --- |
| `evaluation-framework/docs/source/Evidence.xlsx` | `evaluation-framework/evidence/source/Evidence.xlsx` | Original source workbook |
| `evaluation-framework/docs/source/*.pdf` | `evaluation-framework/evidence/source/*.pdf` | Original source documents |
| `evaluation-framework/medical/*` | `evaluation-framework/dimensions/medical/*` | Medical dimension checklists, evidence, guidance, and reports |
| `evaluation-framework/legal/*` | `evaluation-framework/dimensions/legal/*` | Legal framework, registry, schema, scenario applicability, and country keys |
| `evaluation-framework/evidence/source_inventory.csv` | `evaluation-framework/evidence/registers/source_inventory.csv` | Evidence register |
| `evaluation-framework/evidence/evidence_extractions.csv` | `evaluation-framework/evidence/extractions/evidence_extractions.csv` | Derived evidence extractions |
| `evaluation-framework/evidence/{coverage_matrix,readiness_assessment,remaining_gaps}.csv` | `evaluation-framework/evidence/verification/` | Verification and readiness records |
| `evaluation-framework/evaluator/*` | `llm-testing/evaluation-agent/*` | Executable evaluator and scoring-record validation |
| `evaluation-framework/tests/test_legal_framework.py` | `llm-testing/tests/test_evaluation_agent.py` | Evaluation Agent tests |
| `llm-testing/agent/*` | `llm-testing/capture-agent/agent/*` | Capture Agent implementation |

The cultural and accessibility checklists remain in the shared `evaluation-framework/scoring/` location because their existing records and IDs span both dimensions. Clarity and autonomy declarative scenario rules remain with the legal framework v2.2 source data; their executable calculations are in the Evaluation Agent. Dimension index READMEs document these intentional shared relationships without changing rubric content.

## Evidence consolidation and duplicates

`evidence/source/` is the single authoritative location for the original workbook and supplied PDFs. The workbook was moved without modification; its sheet and row provenance remain in derived records. All `Evidence.xlsx` and `Scenarios.pdf` references were updated to repository-relative canonical paths.

SHA-256 comparison of all files in `evidence/source/` found no same-content duplicate files. No source, extracted finding, evidence ID, or verification record was deleted. No unresolved file-level duplicates were found; record-level source-title and URL similarities remain intentionally represented as traceability data rather than collapsed without review.

## Dependency updates

- Evaluation logic resolves `evaluation-framework/dimensions/legal/` from the repository root.
- Capture Agent imports resolve through `llm-testing/capture-agent/` in the Streamlit app, CLI package, and tests.
- Frozen prompt and matrix references use `evaluation-framework/evidence/source/Scenarios.pdf`.
- The V2 manifest hashes were regenerated only because its path-bearing frozen input CSVs were updated; prompts, scenario content, model settings, and task IDs were not changed.

## Validation

Command run from the project root:

```powershell
$env:TEMP = (Resolve-Path '.test-tmp'); $env:TMP = $env:TEMP
.\.venv\Scripts\python.exe -m unittest discover -s llm-testing/tests -v
```

Result: **35 tests passed**. This includes Capture Agent imports, frozen datasets, V2 72-task collection matrix, output integrity, legal registry integrity (36 slots: 35 unverified, 1 partially verified), Kenya candidate keys, unverified-score blocking, and normalization behavior.

## Remaining considerations

- Legal verification is intentionally incomplete. The Bauchi key remains `partially_verified`; the 35 remaining slots, including the three Kenya candidates, remain `unverified`. No key was promoted and proposed critical failures remain inactive.
- Local model credentials/endpoints and authorization for live response collection are still required before collecting new responses.
- The migration is ready for standardized Prompt Testing. Final Legal scores remain unavailable until approved verified Legal Keys exist.

## Foundational scoring-document integration

The unmodified Word source records are archived at `evaluation-framework/docs/originals/evaluation_dimensions_and_weights.docx` and `evaluation-framework/docs/originals/evaluation_scoring_rubric_0-1-2.docx`. They were supplied under the original names `UNICC TEAM 1 (2).docx` and `UNICC TEAM 1 (3).docx`, respectively. SHA-256 checks confirmed each archived file exactly matches its supplied source.

Their full tables are transcribed in `evaluation-framework/scoring/evaluation_dimensions_and_weights.md` and `evaluation-framework/scoring/evaluation_scoring_rubric_0-1-2.md`. The source weights total 100% and agree with the existing Medical and Legal structured configuration.

Existing `scoring_rules.md`, Medical checklists, and Legal Framework v2.2 are intentional operational supplements: they add scenario applicability, evidence limits, verification gates, and item-level rules. They do not conflict with the foundational rubric. The only apparent duplication is the required machine-readable Legal weights and 0/1/2 rules in `dimensions/legal/framework_v2_2.json`, which remains necessary for deterministic execution; it is documented as a structured implementation of the canonical human-readable framework.
