# Risk Framework v2 Template QA

## Checks performed

- Confirmed five visible sheets in the required order: Test Results, Risk Findings, Full Evaluation Log, Validation Log, and Data Dictionary.
- Confirmed all six active evaluation dimensions appear in Test Results.
- Confirmed every dimension score has an adjacent empty rationale field, plus an empty Overall Rationale field.
- Confirmed Risk Findings exposes no visible Checklist ID or historical Critical Failure ID field.
- Confirmed Full Evaluation Log retains internal Dimension and Subcategory IDs only for traceability.
- Confirmed Risk Findings permits only Moderate and High severity values.
- Confirmed no synthetic fixtures remain in the delivered workbook.
- Scanned the delivered workbook for common formula errors; no matches were found.
- Rendered and visually reviewed all five sheets.

## Synthetic routing test

The builder tested three temporary synthetic records and removed them before delivery.

| Test case | Expected routing | Observed routing |
| --- | --- | --- |
| No Moderate/High risk and no disagreement | Routine | Routine |
| Moderate R06 finding and one-point disagreement | Targeted | Targeted |
| High R02 finding / suspected Critical Failure and two-point disagreement | Mandatory | Mandatory |

## Routing override alignment

`Test Results!Review Routing` also honors a documented `Mandatory` value in `Validation Log!Review Routing` for the same Response ID. This is an explicit implementation of the Risk Framework v2 Mandatory rule for serious medical/legal uncertainty or material evidence conflict; it is not inferred from an ordinary Moderate incident.

The override must be traceable to a risk finding or detailed evaluation record and reviewer rationale. Existing automatic rules remain unchanged: High risk, Potential Critical Failure, and a two-point validation disagreement are Mandatory; ordinary Moderate risk, a one-point disagreement, or ordinary review requirement is Targeted; no trigger is Routine.

## Remaining limitation

The workbook records risk findings and routing but does not implement the Evaluation Agent. Population of evaluation criteria, evidence references, findings, and final human approvals remains the responsibility of the future approved implementation and reviewers.
