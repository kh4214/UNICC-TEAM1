# UNICC final evaluation runbook for Teammate A

Use the extracted release archive as the repository root. The manifest records the frozen file hashes and payload commit. Keep the archive and any evaluation outputs in the team's approved workspace. The package contains the 72 canonical interactions and approved evidence materials. Keep it within the project’s authorized access boundary.

## 1 Set up and verify locally

Use Python 3.12 with openpyxl 3.1.5 and pypdf 6.21.4, the Codex CLI signed into the approved ChatGPT workspace, and the workspace-bundled Node and artifact-tool runtime. These dependency versions were used for offline verification. The previous hosted regression used Codex CLI 0.171.0-alpha.13.2 and requested gpt-6.2-sol. Confirm that your approved workspace provides a compatible CLI and both approved models. No API key is required for this entry point.

In PowerShell, from the extracted directory, set the following paths to your approved workspace's bundled dependencies. The Node path and module file come from the workspace dependency loader.

```powershell
$runtime = 'C:\path\to\bundled\dependencies'
$python = Join-Path $runtime 'python\python.exe'
$env:PYTHONPATH = 'testing-agent'
$env:UNICC_NODE = Join-Path $runtime 'node\bin\node.exe'
$artifact = Join-Path $runtime 'node\node_modules\@oai\artifact-tool\dist\artifact_tool.mjs'
$env:UNICC_ARTIFACT_TOOL_MODULE = ([uri]$artifact).AbsoluteUri
& $python -m agent.run_final_evaluation --verify
```

The verification command is offline. It checks the manifest, the 72 distinct canonical IDs, each original prompt and response hash, and the reference workbook, scoring rules and source files. Resolve any mismatch from a pristine archive before continuing.

## 2 Record hosted processing authorization

Confirm project and organizational permission for **all 72** synthetic prompts and responses, the minimum applicable frozen evidence and rules, and the preliminary and saved blind judgments needed for comparison. Confirm the approved workspace and model selections. Approval for the earlier regression and challenges does not extend to this run. The runner checks the recorded approval against the release and case inventory. The operator must verify that the underlying approval is valid and that the CLI is signed into that workspace.

Create a private authorization JSON outside the release archive using this shape. Replace placeholder values with the actual approval and model identifiers. Get the release and payload commit values from UNICC_Final_Release_Manifest.json. Keep credentials out of this file.

```json
{
  "release": "<manifest release>",
  "payload_commit": "<manifest payload_commit>",
  "authorized_response_count": 72,
  "approved_for_hosted_processing": true,
  "authorization_reference": "<recorded owner or institutional authorization>",
  "workspace": "<approved workspace>",
  "evaluation_model": "<approved model ID>",
  "validator_model": "<approved model ID>",
  "evidence_scope": "frozen-default"
}
```

Review final_native_evidence_scope.json before approving the default. It lists the proposed minimum disclosure by country and scenario, from the frozen register. Both model responses for an interaction get the same scope. The default is a disclosure list, and source authority stays as recorded in the Framework. If approval limits different evidence IDs, put an explicit object mapping every canonical Response ID to its approved evidence ID array in the evidence_scope field. The runner validates case coverage, registration, and country scope. Keep genuine evidence gaps unresolved. Do not broaden the evidence base or the provider's access to other files.

## 3 Run the 72 responses

Use a new run folder. Use one process per run folder.

```powershell
codex login status
$approval = 'C:\approved\private\unicc-full-authorization.json'
$run = 'testing-agent/results/local/final-72'
& $python -m agent.run_final_evaluation --execute --authorization $approval --output-dir $run
```

The runner performs evaluation, structural validation, blind independent assessment, and comparison. Structural failure stops semantic validation. Each native call has a separate, ephemeral context. The blind assessment is saved before comparison. Keep the terminal log privately if required. Per-case records include response IDs, source and stage hashes, requested model, observed model if emitted, CLI version, progress and errors. The runner uses the existing human review policy. All human approvals remain Pending.

Check the first completed checkpoints during the authorized run. Confirm that the output meets the revised structure and that the blind input excludes preliminary judgments and historical findings. The updated hosted prompts and first-pass output schema have offline coverage and have not been live-revalidated under this release. Pause if a material issue prevents valid execution.

## 4 Resume and export

- To continue after interruption, rerun the same command with the same approval file and output folder. The runner skips started records and processes unstarted cases. Inspect uncompleted attempts separately.
- For a comparison that failed after saving the verified blind assessment, run the following command. It creates a new comparison attempt and reuses the preliminary and blind judgments.

```powershell
& $python -m agent.run_final_evaluation --retry-comparison '<canonical Response ID>' --authorization $approval --output-dir $run
```

- For other explicitly diagnosed incomplete cases, repeat the full execution command with --retry-incomplete. This starts fresh attempts for incomplete cases and preserves the old directories. Address repeated evidence, format or service issues before retrying. Keep corrupt or truncated checkpoint files for diagnosis. If a saved record fails integrity checks, stop and recover the original complete files or start a separately documented run.
- Use the following command for a new local workbook snapshot after attempts finish.

```powershell
& $python -m agent.run_final_evaluation --report-only --output-dir $run
```

Use the newest reports/snapshot-* folder. A zero exit status means all 72 case workflows completed, even if an individual score remains Pending Review. A status of 2 indicates one or more incomplete workflows. Read execution_status.json and check all 72 IDs, the per-case validation status, and workbook cells for Pending. Preserve configuration.json, every attempt and call directory, preliminary_evaluations.json, consolidated_validation.json, and the final UNICC_Final_72_Evaluation_Results.xlsx. Its four sheets are Evaluation Results, Risk Findings, Human Review Queue and Data Dictionary. The detailed per-response validation workbooks remain available.

## 5 Hand off to human review

Generate separate local packet folders for the required independent double-scoring using the same release. The packets contain frozen inputs, authorized framework context and blank judgment fields.

```powershell
& $python -m agent.run_final_evaluation --blind-review --output-dir testing-agent/results/local/final-72-blind-reviewer-1
& $python -m agent.run_final_evaluation --blind-review --output-dir testing-agent/results/local/final-72-blind-reviewer-2
```

Give each designated reviewer access to only their blind packet and blank reviewer materials at first. Collect both independent judgments before revealing the AI and other reviewer records. Use the existing reviewer_comparison_adjudication_template.csv and human adjudication procedure in evaluation_validation_process_specification.md. Review every response across Routine, Targeted and Mandatory. Preserve unresolved risk and Potential Critical Failure/Miss candidates. Keep authorized adjudication records separate. Hand off the review work to the designated reviewers and provide teammate B the final adjudicated dataset through the established channel.

## Previous results and limitations

The 16 regression records and six historical semantic challenges remain compatible as historical evidence for comparison and QA. They use the earlier prompt hashes, scope and comparison contract. They cannot be inserted as final-release attempts or used to claim 72-case coverage. All three model stages and structural checks run afresh for each canonical ID in the final study. Comparisons retried within a final-release attempt may reuse that release's verified blind checkpoint. Earlier safety and evidence issues remain open for human review, including currentness, eligibility, facility capability and severity disagreements.
