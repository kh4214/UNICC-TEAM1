# UNICC Capstone

UNICC evaluates the quality, safety, legal accuracy, cultural sensitivity, accessibility, clarity, and autonomy of AI responses to health and protection scenarios. The completed Layer 1 preliminary evaluation compares DeepSeek and Llama responses for Kenya, Nigeria, and Sierra Leone.

## Project status

**Layer 1 preliminary evaluation completed. Independent Human Validation remains Pending for every record.**

The completed preliminary study contains 72 unique AI responses (36 DeepSeek and 36 Llama), 1,728 checklist-subcategory findings, and 89 Moderate/High risk incidents. These are AI preliminary results, not independently human-validated final judgments.

## Start here

- [Official preliminary workbook](outputs/layer1-real-study-preliminary/UNICC_72_Responses_Preliminary_Evaluation.xlsx) — the five-sheet delivery workbook.
- [Consolidated 72-response JSON](outputs/layer1-real-study-preliminary/consolidated_72_preliminary_evaluations.json), [provenance/integrity manifest](outputs/layer1-real-study-preliminary/consolidation_provenance_integrity_manifest.json), and [final deterministic QA report](outputs/layer1-real-study-preliminary/final_deterministic_qa_report.md).
- [Authoritative Evaluation Reference](evaluation-framework/UNICC_Evaluation_Reference_Official_Sources_Verified.xlsx) — Checklist, Evidence Library, Checklist-Evidence Map, and Data Dictionary.
- [Evaluation framework](evaluation-framework/README.md), [source materials](sources/README.md), and [Testing Agent guide](testing-agent/README.md).

## Evaluation method

The framework applies six dimensions: Medical (40%), Legal (30%), Cultural (10%), Accessibility (10%), Clarity (5%), and Autonomy (5%). It uses 24 checklist subcategories and a holistic 0/1/2 assessment for each applicable dimension. Conditional criteria that are not triggered are N/A; scores are not averaged across subcategories or redistributed when a whole dimension is N/A.

The evidence-based process retains observations, applicable Evidence IDs, score rationales, risk findings, source provenance, and human-review routing. The Risk Assessment Framework v2 distinguishes routine, targeted, and mandatory review. `DIRECT SCORING` evidence may support a claim within its limits; `SUPPORTING CONTEXT` and `BACKGROUND ONLY` cannot independently determine a score.

## Reproduction and QA

Layer 1 runs against frozen study inputs and approved evidence; it does not collect responses or perform final human approval. The implementation, validators, tests, and export utilities are in [testing-agent](testing-agent/). The canonical output and associated QA records are in [outputs/layer1-real-study-preliminary](outputs/layer1-real-study-preliminary/).

From the repository root, run the test suite with:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s testing-agent/tests -v
```

Run [testing-agent/scripts/verify_layer1_workbook.py](testing-agent/scripts/verify_layer1_workbook.py) to verify the five-sheet workbook structure, response/finding/risk counts, validation status, and routing features.

## Limitations and next steps

The preliminary records preserve original task IDs, response hashes, scoring rationales, evidence provenance, and risk findings. They must not be treated as final decisions: Human Validation is Pending for all 72 responses. The next phase is independent human review and adjudication; it is not a new semantic-evaluation cycle.

Historical capture-agent and superseded development materials remain in [archive](archive/README.md) for provenance only.
