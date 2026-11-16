# UNICC Capstone

This repository separates evaluation standards from LLM response collection. It preserves the underlying research, original sources, legal verification status, and frozen prompt data.

## Repository layout

- `evaluation-framework/` — declarative dimensions, evidence, scoring policies, reviewer guidance, and reports. It does not collect model responses.
- `llm-testing/` — the Capture Agent, frozen prompts and task matrices, response collection utilities, executable Evaluation Agent, and agent tests.
- `testing-agent/` — standardized empty results template and the separately traceable historical raw-response workbook.
- `evaluation-framework/evidence/source/Evidence.xlsx` — canonical, unchanged original evidence workbook (68 populated source records).

The six dimensions are indexed in `evaluation-framework/dimensions/`: medical (40%), legal (30%), cultural (10%), accessibility (10%), clarity (5%), and autonomy (5%). The canonical [dimensions and weights](evaluation-framework/scoring/evaluation_dimensions_and_weights.md) and [0/1/2 rubric](evaluation-framework/scoring/evaluation_scoring_rubric_0-1-2.md) are in `evaluation-framework/scoring/`; dimension-specific files supplement them.

## Workflows

For local response collection, run `setup.bat` and then `start.bat` from `llm-testing/`. Frozen prompts and task matrices are in `llm-testing/data/`; locally collected raw responses are written under `llm-testing/outputs/` and are intentionally Git-ignored.

Run tests from the repository root with:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s llm-testing/tests -v
```

Response collection may proceed while Legal Verification remains incomplete. Final Legal scoring requires verified and approved Legal Keys.

The current Codebook is retained unchanged at `evaluation-framework/docs/codebook/UNICC_Codebook.docx`. This repository is a Development Baseline: the consolidated Evaluation Reference stores scenario IDs separately from Codebook topic/subcategory IDs, and only explicitly documented relationships are populated. Unmapped subcategories, incomplete applicability rules, and unverified evidence remain subject to human review; the repository is not approved for autonomous final scoring. See `INTEGRATION_AUDIT.md` and `testing-agent/results/historical_data_migration_report.md` for current limitations and traceability.

See `MIGRATION_REPORT.md` for the reorganization inventory, evidence consolidation, and validation results.

For a concise map of authoritative inputs, preserved historical material, supporting tools, and validation commands, see `REPOSITORY_GUIDE.md`.
