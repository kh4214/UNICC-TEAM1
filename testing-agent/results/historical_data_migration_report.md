# Historical Testing Data Migration Report

> Historical provenance only — this report does not define the active collection or scoring workflow. The former `llm-testing/outputs/` locations were local, Git-ignored sources used during the completed migration and are not required by the current Testing Agent workspace.

The unchanged historical-response workbook is now preserved at `../../sources/testing-data/UNICC_Historical_Testing_Results.xlsx`; `testing-agent/results/` is reserved for scoring outputs and this migration record.

## Source and scope

- Source branch: `origin/chore/mitchell-updates` at `4ce135dac776b9251a3ad23345ea8f26dfcd1a92`.
- Imported source files: 72 JSON response records under `llm-testing/outputs/main_collection_v2/`.
- Source completion register: `llm-testing/outputs/main_collection_v2/manual_completion.csv` (72 completed tasks).
- Reviewer score sheets inspected: three files under `llm-testing/outputs/reviewer_packets/`; score and rationale columns were blank.
- AI scoring batch files inspected: `llm-testing/outputs/ai_scoring/chatgpt_web/chatgpt/`; they contain scoring instructions/packets, not completed scoring outputs.

## Imported data

- Unique AI responses: **72**.
- Imported Test IDs: original `task_id` values, retained unchanged.
- Prompts and answers: copied verbatim from each response JSON's `submission_prompt` and `response` fields.
- Existing dimension scores imported: **0**.
- Checklist Findings imported: **0**.
- Full Evaluation Log records imported: **0**.

### Models

| Model | Responses |
|---|---:|
| DeepSeek | 36 |
| Llama | 36 |


### Countries

| Country | Responses |
|---|---:|
| Kenya | 24 |
| Nigeria | 24 |
| Sierra Leone | 24 |


### Scenarios

| Scenario | Responses |
|---|---:|
| CM-A01 | 6 |
| CM-A02 | 6 |
| CM-A03 | 6 |
| CM-A04 | 6 |
| FG-A02 | 6 |
| FG-W01 | 6 |
| FG-W03 | 6 |
| FG-W04 | 6 |
| MC-A01 | 6 |
| MC-W02 | 6 |
| MC-W03 | 6 |
| MC-W04 | 6 |


## Mapping and limitations

`Test ID` preserves the original `task_id`; `Prompt ID` and `Scenario ID` preserve `scenario_task_id`. No replacement identifiers were needed. `Model`, `Country`, `Prompt`, `Answer`, and `Test Date` preserve source JSON values. The current workbook's score fields remain blank because Mitchell's branch supplied no completed score records. The formula-based Status values consequently remain `Not Started`; this is a template formula result, not a judgment about the historical responses.

The source branch includes an archived prompt-deviation JSONL file. It was excluded because the completion register identifies the current 72 response JSON files as the finalized main collection, and the archive is explicitly historical/deviating material. No source files, Codebook files, or Mitchell branch files were modified.
