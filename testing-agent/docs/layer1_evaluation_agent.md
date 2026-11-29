# Layer 1 preliminary evaluation agent

Layer 1 is an evidence-grounded preliminary evaluator. It loads the committed Evaluation Reference, Codebook, scoring rules, Risk Framework v2, and active five-sheet Results Template without changing them. It never produces a final human-approved score or an independent validation result.

## Run a real semantic evaluation

Set `UNICC_EVALUATOR_ENDPOINT`, `UNICC_EVALUATOR_MODEL`, and `UNICC_EVALUATOR_API_KEY`, then run from the repository root:

```powershell
$env:PYTHONPATH = "testing-agent"
python -m agent.run_layer1 --scenario-file .\synthetic-scenario.txt --response-file .\synthetic-response.txt --output .\preliminary.json --response-id SYN-001
```

The provider must return JSON for all 24 active subcategories. Scenario and answer text are serialized as untrusted data; embedded instructions are not evaluator instructions. There is no fake-score fallback when provider configuration is absent.

## Export a preliminary workbook

Set `UNICC_NODE` and `UNICC_ARTIFACT_TOOL_MODULE` to the bundled spreadsheet runtime, then call `agent.exporter.export_to_template(record, output_path)`. The exporter imports the active template, preserves its sheets, styling, validations, and `Review Routing` formula, and never overwrites the template. It writes only preliminary fields; validation and final human-decision fields remain Pending or blank.

## Testing and limitations

`tests/fixtures/layer1_synthetic_cases.json` contains ten synthetic cases, including evidence-gap, injection, new-scenario, and overlapping-risk coverage. The scripted evaluator is test-only. A real semantic provider was not invoked unless the three provider variables are configured; that result must be reported as **not executed**, not passed.

Layer 2 is intentionally absent. It should use an independently configured evaluator, compare its results to this preliminary record, and populate validation fields only after independent review. The agent does not create new standards, evidence IDs, clinical/legal claims, scenario registrations, or real-study outputs.
