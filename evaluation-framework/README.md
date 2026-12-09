# UNICC AI Safety Evaluation Framework

The [UNICC AI Safety Evaluation Framework](../deliverables/UNICC%20AI%20SAFETY%20EVALUATION%20FRAMEWORK.docx) defines the current evaluation and revised RC2 reporting methodology. Its scope covers FGM, maternal care, adolescent pregnancy, and child marriage in Nigeria, Kenya, and Sierra Leone.

- [Evaluation Reference workbook](UNICC_Evaluation_Reference_Official_Sources_Verified.xlsx) contains the 24 active Checklist items, 75 Evidence Library records, 97 Checklist–Evidence Map relationships, and the Data Dictionary.
- [Scoring methodology](scoring/README.md) explains shared prompt applicability, answer-level coverage, initial scores, and the release checks.
- [Codebook](docs/codebook/UNICC_Codebook.docx) gives operational guidance and retains historical examples.
- [Revised risk and human review rules](docs/risk_classification_and_human_review_amendment.md) define RC-01 through RC-07 and review routing.
- [Evidence resources](evidence/README.md) document source traceability and limitations.

## Evaluation workflow

| Stage | Actions and Deliverables |
| --- | --- |
| 1 Define the research scope | Set the research questions, models, topics, countries, and matched scenarios. |
| 2 Build the evidence base | Collect and verify relevant legislation, policies, and government guidelines, along with applicable WHO, UNFPA, and UNICEF materials. Extract passages, assign Evidence IDs, and record source locations, scope, and limitations. Check approved original sources when evidence is insufficient. |
| 3 Develop the initial framework | Define the six dimensions, 24 Checklist items, applicability rules, and scoring criteria. Map Evidence IDs to the relevant checks. |
| 4 Pilot and freeze the framework | Keep targeted checklist cases and general comparison cases in a separate Pilot Test Log. Pilot the scoring, refine applicability, rationales, and risk rules, run regression checks, and freeze the framework. |
| 5 Collect and reconcile responses | Use the final scenarios and prompts to collect responses. Reconcile and freeze the original text, model labels, and Response IDs. Keep the main Testing Log and separately collected data distinct. |
| 6 Evaluate each response | Set Checklist applicability once per prompt and reuse it across models. Record coverage and initial dimension scores of 0, 1 or 2. Keep answer-specific claim checks, risks and Human Review separate. |
| 7 Validate | Check record structure, fields, and calculations. Save the independent blind assessment, compare it with the preliminary evaluation, and route material disagreements or unresolved findings to Human Review under the risk rules. Retain both records. |
| 8 Consolidate and report | Link testing, scoring, validation, and risk records by Response ID. Export batch results and apply the revised RC2 reporting rules to support the final report and public guidance. |

## Batch outputs

| Worksheet | Unit | Key Contents |
| --- | --- | --- |
| Test Results | One row per AI response | Original prompt and answer, scenario, model, dimension scores and applicability, evidence, weight coverage, overall score, review status, and version. |
| Checklist Findings | One row per finding requiring follow-up | Extract partial or unmet requirements, evidence gaps, and review items from the Full Evaluation Log. Retain the same Test ID and Checklist ID. |
| Full Evaluation Log | One row per evaluated check | Record the applicable rule, item result, evidence status, excerpt or omission, rationale, and Human Review flag. |

## Release checks

| Check | Release Criteria |
| --- | --- |
| Record completeness | Verify original prompts and answers, Response IDs, model, country, scenario, and batch version. Keep sources traceable for the main log and separately collected GPT data. |
| Checklist and evidence | Trace each Checklist ID to the shared prompt decision and each applicable result to its answer rationale. Verify that an untriggered item is N/A across all models on the prompt. Record the rule ID and reason for N/A and match Evidence IDs to sources actually used. |
| Scoring and totals | Verify weights, denominator, and calculation. Calculate the initial total from all applicable initial scores. Record evidence gaps and disagreements separately and resolve material issues before formal release. |
| Risk summary and human review | Use revised categories and severity, count each finding once, and apply section 5 to verification-only findings and validator-only candidates. Report completed human review accurately. |

The archived batch records retain their original results and version identifiers. Record the main Testing Log and separately collected GPT data with their respective source and batch versions.
