# LLM Testing

This directory executes standardized prompt collection and evaluation without redefining the evaluation framework.

- `capture-agent/agent/` — local/manual collection, browser/VPN safeguards, records, revisions, and task coordination.
- `evaluation-agent/` — executable scoring and scoring-record validation. It reads canonical rules and country keys from `../evaluation-framework/`; it does not duplicate them. The human-readable foundation is [dimensions and weights](../evaluation-framework/scoring/evaluation_dimensions_and_weights.md) and the [0/1/2 rubric](../evaluation-framework/scoring/evaluation_scoring_rubric_0-1-2.md); the agent retains structured JSON for deterministic runtime use.
- `data/` — frozen prompts, scenario data, and task matrices. The active V2 matrix has 72 model tasks across the 12 canonical scenarios and three countries.
- `tests/` — Capture Agent and Evaluation Agent tests.
- `outputs/` — created only during local collection; raw responses remain unchanged and are Git-ignored for privacy and operational safety.

Run `setup.bat`, then `start.bat`, from this directory for the local Streamlit collection interface. The interface writes verbatim responses with metadata and integrity hashes.

Response collection may proceed while Legal Verification remains incomplete. Final Legal scoring requires verified and approved Legal Keys.

## Standardized results template

`../testing-agent/templates/UNICC_Testing_Results_Template.xlsx` is the empty standardized output template for the 144-response evaluation. It preserves score results, exception findings, and full checklist-level evaluation records, including automatic N/A weight adjustment and Final Score formulas. It is an output template only; it does not replace the original framework source files or the separately maintained Codebook.

## Historical results

`../testing-agent/results/UNICC_Historical_Testing_Results.xlsx` contains the traceable raw-response migration from Mitchell's `chore/mitchell-updates` branch. It preserves the source prompts, answers, models, countries, and identifiers without assigning new scores. See the adjacent migration report for source paths and limitations; the reusable blank template remains unchanged.
