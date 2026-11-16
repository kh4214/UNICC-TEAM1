# Repository Guide

## Authoritative active inputs

| Purpose | Location | Use |
|---|---|---|
| Codebook | `evaluation-framework/docs/codebook/UNICC_Codebook.docx` | Current six-dimension process, weights, scoring terminology, and review gates. |
| Evaluation Reference | `evaluation-framework/templates/UNICC_Evaluation_Reference.xlsx` | Structured Checklist, Evidence Library, and Data Dictionary for future Testing Agent work. |
| Scoring criteria | `evaluation-framework/scoring/` and `evaluation-framework/dimensions/` | Current rubric, applicability guidance, medical criteria, legal keys, and scenario applicability. |
| Evidence sources and registers | `evaluation-framework/evidence/` | Original sources, extracted evidence, source register, and verification status. |
| Blank results template | `testing-agent/templates/UNICC_Testing_Results_Template.xlsx` | Reusable 144-response output format. |

## Historical and preserved material

| Purpose | Location | Notes |
|---|---|---|
| Historical model responses | `testing-agent/results/UNICC_Historical_Testing_Results.xlsx` | 72 raw responses, intentionally unscored. |
| Historical migration record | `testing-agent/results/historical_data_migration_report.md` | Source branch, fields, and migration limitations. |
| Original evidence documents | `evaluation-framework/evidence/source/` and `evaluation-framework/evidence/legal/primary_sources/` | Preserve in place; derived records point to these paths. |
| Original framework files | `evaluation-framework/docs/originals/` | Unmodified source documents retained for provenance. |
| Prior working notes | `evaluation-framework/reports/history/` and `llm-testing/docs/history/` | Historical context, not authoritative scoring inputs. |
| Draft collection inputs | `llm-testing/data/drafts/` | Pending-review artifacts; do not use as finalized testing inputs. |

## Supporting tools

`llm-testing/capture-agent/` contains response-collection and integrity components. `llm-testing/evaluation-agent/` contains current scoring-record and legal-key validation support. `llm-testing/scripts/` contains preparation, collection, export, and verification utilities. Existing tests live in `llm-testing/tests/`.

Run the repository checks from the repository root:

```powershell
./.venv/Scripts/python.exe -m unittest discover -s llm-testing/tests -v
```

## Development Baseline constraints

The future Testing Agent must use the Codebook and Evaluation Reference as its authoritative inputs, while preserving source-specific verification and review gates. It must not infer unmapped topic/subcategory relationships, unresolved R1/R2/O applicability, or unverified medical and legal conclusions. See `INTEGRATION_AUDIT.md` for the full Development Baseline limitations.
