# Frozen parallel Layer 1 evaluation run

The allocation in `task_allocation_manifest.json` is frozen.  Each worker may assess only task IDs listed under their `worker_id`; do not alter assignments or write to another worker's directory.

## Isolation

Use a separate local clone or Git worktree per worker, all checked out at the same commit and containing the same canonical dataset, framework, evidence, and frozen manifest.  Do not share an active working directory.  For example, create one worktree for each worker from the same branch, then copy the frozen `parallel-evaluation/` directory unchanged into each worktree if it is not already present.

## Per-task workflow

1. Confirm the task ID appears in your worker's manifest entry and is absent from that worker's `completed_task_ids.json`.
2. Prepare only that input with:

   ```powershell
   & '.\.venv\Scripts\python.exe' testing-agent\scripts\prepare_direct_evaluation.py --task-id <TASK_ID> --evidence-per-criterion 2
   ```

3. Perform the direct semantic assessment under the existing 24-finding/six-dimension schema.  Do not use previous evaluation rationales as a target.
4. Validate with `Layer1Agent._validate_and_build`, verify canonical prompt/response hashes, then atomically save UTF-8 JSON to `parallel-evaluation/<WORKER_ID>/individual/<TASK_ID>.json`.
5. Only after a successful local validation, append that task ID to `parallel-evaluation/<WORKER_ID>/completed_task_ids.json`.

Never write to `codex-evaluations/individual/` or its shared `completed_task_ids.json` during the parallel run.  The central merge must validate each isolated record against the frozen manifest before copying it into the shared evaluation location.

## Safety and consistency

- Keep the canonical dataset, evidence library, framework, risk rules, and frozen manifest read-only.
- Use only the assigned output directory and local checkpoint.
- Record only Moderate/High risks; route High risks to Mandatory human review.
- Preserve human validation as Pending and do not export the final workbook until the centralized merge confirms all 72 unique records.
