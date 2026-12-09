# Evaluation Workflow

The final report documents eight stages for evaluating AI health and protection guidance. Use this workflow to trace a result from its original prompt and answer through scoring, validation, and reporting. [Final report, Chapter 5](../deliverables/UNICC%20TEAM%201%20Final%20Report.docx)

```mermaid
flowchart TD
    Scope["1. Define the research scope"] --> Evidence["2. Build and verify the evidence base"]
    Evidence --> Framework["3. Develop the checklist and scoring framework"]
    Framework --> Pilot["4. Pilot, refine, and freeze the framework"]
    Pilot --> Collect["5. Collect and reconcile responses"]
    Collect --> Score["6. Evaluate each response"]
    Score --> Validate["7. Validate and route findings for review"]
    Validate --> Report["8. Consolidate and report results"]
```

| Stage | What to record |
| --- | --- |
| 1. Define scope | Specify research questions, countries, topics, models, matched scenarios, and run conditions. |
| 2. Build evidence | Verify sources and record Evidence IDs, source locations, jurisdiction, population, and limitations. |
| 3. Develop the framework | Map evidence to the 24 checklist items and define applicability, scoring, and risk rules. |
| 4. Pilot and freeze | Keep pilot cases separate, refine the rubric, rerun regression checks, and record the frozen version. |
| 5. Collect responses | Retain the exact prompts and answers, model labels, conditions, and Response IDs. Keep the main and supplementary collections traceable separately. |
| 6. Evaluate responses | Decide checklist applicability once per prompt across models. Record answer-level coverage, initial dimension scores, claim checks, and risk findings. |
| 7. Validate | Check required fields and calculations. Save the blind independent assessment before comparing judgments. Route unresolved material findings to Human Review. |
| 8. Consolidate and report | Join testing, scoring, validation, and risk records by Response ID. Check totals, revised severity, evidence traceability, and review status before formal release. |

## Working files

- [Evaluation framework and release checks](../evaluation-framework/)
- [Scoring methodology and prompt applicability template](../evaluation-framework/scoring/)
- [Risk classification and Human Review rules](../evaluation-framework/docs/risk_classification_and_human_review_amendment.md)
- [Testing log](../deliverables/01_testing_log/) and [evaluation workbooks](../deliverables/Evaluation%20Results/)
