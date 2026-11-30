# UNICC Testing Agent

Final RC1 uses the native Codex workflow described in the [execution runbook](docs/UNICC_Final_Evaluation_Runbook.md). Verify the authorized private archive before using the runner. It supplies the canonical collection, evidence and workbook inputs.

The [agent package](agent/) contains the evaluation, validation and Excel reporting components. The [offline tests](tests/) cover deterministic checks, native interfaces and the human review boundary. The full suite also uses private research and historical compatibility fixtures. The [Team Guide](docs/UNICC_Framework_Update_and_Team_Guide.md) explains review and adjudication.

Local run outputs belong under testing-agent/results/local. Keep the original preliminary judgments, blind checkpoints and unresolved safety candidates for independent human review.
