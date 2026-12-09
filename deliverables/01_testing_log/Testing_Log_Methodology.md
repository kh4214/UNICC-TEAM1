# UNICC testing log

**Authorized reviewer copy · Main Collection v2 · 72 completed collections**

The unit of record is one original response. The log contains 12 base scenarios, each localized to Kenya, Nigeria and Sierra Leone. The same country-specific prompt was used for both model labels, giving 36 paired conditions and 72 responses. The topics are Maternal Care, Child Marriage and female genital mutilation (FGM). Each topic and country contributes 24 responses. The handoff records 36 adolescent-track and 36 adult-track responses. Those tracks describe the scenario design. For example, FG-A02 is an adolescent-track case involving a younger sister whose age varies by country.

[Testing_Log.csv](Testing_Log.csv) preserves the historical Test ID, RC2 Response ID, base Scenario ID, verbatim prompt and exact model label. Test ID and Response ID are identical on this release. Read the prompt and local slot fields together for age, location, family circumstances and access constraints. All entries use study identifier `R1`.

| Recorded tool family | Exact model label | Responses |
| --- | --- | ---: |
| DeepSeek | `deepseek-r1-distill-llama-8b` | 36 |
| Llama | `llama3.1:8b` | 36 |

## Collection and evaluation

The team recovered the original results from the historical workbook. The log reconciles that workbook to the Main Collection v2 task and prompt manifests and the frozen RC2 inputs. `Source Test Date` is the exact stored UTC field. The timestamps all fall on November 15, 2026 UTC (November 14 in New York). Their meaning as live query timestamps could not be established from the import. The collection interface, system prompt, sampling settings, generation session details and more granular deployment versions were unavailable in the frozen collection records. The settings field remains blank. RC2 evaluation timestamps describe a separate later activity.

A response reference identifies the JSON record by exact `task_id` and its `response` field. The workbook reference gives the original answer cell. The bracketed ID lookup in these references is descriptive notation. Paths in CSV source columns are relative to the repository root. Match the Response ID to the same ID in the [evaluation results](../02_ai_safety_evaluation/AI_Safety_Evaluation_Results.csv).

Frozen evaluation evidence scope lists the references available to the evaluator for the case. Scoring Evidence IDs list sources actually recorded on criterion findings, which can be fewer. Both refer to [the authoritative Evaluation Reference](../../evaluation-framework/UNICC_Evaluation_Reference_Official_Sources_Verified.xlsx). The source prompt path preserves its historical spelling. The current source copy is [Scenarios.pdf](../../sources/original-evidence/source/Scenarios.pdf).

See [integrity and unresolved records](Testing_Log_Integrity_Summary.md) and the [source inventory](../quality_assurance/Source_Inventory.md).
