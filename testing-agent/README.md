# Testing Agent workspace

The Testing Agent implementation is the next project phase. The retired Capture Agent is preserved only under `../archive/capture-agent/`; it is not an operational dependency. This directory provides the Testing Agent boundary and current local Python extraction utilities.

## Authoritative inputs

- Framework: `../evaluation-framework/UNICC_Evaluation_Reference_Official_Sources_Verified.xlsx`
- Original LLM responses, frozen scenarios, prompts, matrices, and manifests: `../sources/testing-data/`
- Original evidence: `../sources/original-evidence/`

## Active output baseline

- **Active Evaluation Agent output template:** `../outputs/risk-framework-v2-integration/UNICC_Testing_Results_Template_Risk_Framework_v2.xlsx`. This is the five-sheet Risk Framework v2 template and the only template to select for future Evaluation Agent development.
- **Risk assessment specification:** `docs/risk_assessment_framework_v2.md`.
- `templates/UNICC_Testing_Results_Template.xlsx` is the preserved historical four-sheet baseline only. It must not be selected as the active output format.

Use **Checklist** to evaluate requirements. Use **Checklist-Evidence Map** and **Evidence Library** only when a score depends on an external factual, medical, legal, service, or country-specific claim. The Map is traceability, not a second scorecard.

## Approved scoring workflow

1. Identify country, topic, claims, and applicable Subcategories (`AON`, `RQ1`, `RQ2`, `OPT`).
2. Mark untriggered conditional criteria N/A; N/A is not Score 0.
3. Evaluate applicable Subcategory Content and retain concise observations.
4. Assign one holistic 0/1/2 score per Dimension using the approved rubric.
5. Apply existing weights only to final Dimension scores.
6. Retain rationale, Evidence IDs used, and Human Review flags.

If an entire Dimension is N/A, keep it N/A and flag total-score treatment for human approval. Do not redistribute weights or produce a normalized total.

## Layout

- `agent/` — Layer 1 preliminary evaluation implementation.
- `scripts/` — active local Python prompt/extraction and record-integrity utilities.
- `tests/` — frozen-dataset integrity check.
- `results/` — historical migration notes and future scoring outputs; original historical LLM responses are in `../sources/testing-data/`.
- `templates/` — preserved historical results template; not the active Evaluation Agent output format.

Run the integrity test from the repository root:

```powershell
.\.venv\Scripts\python.exe -m unittest testing-agent/tests/test_frozen_dataset_integrity.py -v
```

## Layer 1 preliminary evaluation

`agent/` now contains the preliminary-only Layer 1 loader, semantic-provider interface, evaluation engine, and active-template exporter. It uses the five-sheet template above, produces JSON plus an optional preliminary export, and leaves independent validation and final human approval to a future Layer 2. See [Layer 1 setup and limits](docs/layer1_evaluation_agent.md).
