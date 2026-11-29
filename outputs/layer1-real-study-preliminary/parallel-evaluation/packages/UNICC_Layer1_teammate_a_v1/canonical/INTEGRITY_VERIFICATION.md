# Canonical collection integrity verification

Verified on 2026-11-29 before any teammate_a semantic scoring.

## Included owner-supplied artifacts

- `recovered_main_collection_v2.json` — SHA-256 `bbdef979bc314280c376c918780480473f8a642333f9dbf31cef9526970ea0c3`
- `recovered_collection_integrity_manifest.json` — SHA-256 `612ea28f5e34c20e61c16b2ecd2d3b73754161d3e65c25bc8f9975da4dec9b68`
- `task_allocation_manifest.json` — unmodified frozen allocation copy, SHA-256 `908c454634d120acfdacde201d8dd0b75381877104a97561a153e07899a5ebf1`

The collection digest equals `bundle_sha256` in the integrity manifest. The collection contains 72 unique records: 36 DeepSeek and 36 Llama. Its task-ID digest is the SHA-256 of the lexically sorted IDs joined with a single LF (`0x0A`) character; it equals manifest `task_ids_sha256` `8efd9810e80f594c49b324cb8e083786e2b174813180bf8f63f2b817312145d3`.

## Hash conventions — no metadata change proposed

`task_allocation_manifest.json.canonical_dataset.sha256` identifies the recovered collection bundle (`bbdef...`). Each assigned record's `dataset_sha256` identifies the frozen prompt CSV (`sources/testing-data/main_collection_prompts.csv`, `58b20c7c5f4a9255d63a7fa9dc1d06bbd4cb3768ecfb505e365b25d73681cb9d`). These are distinct, correctly scoped hashes—not a stale allocation or a wrong dataset version.

All 16 `teammate_a` task IDs occur exactly once in the canonical collection and in `assigned_tasks.json`. For every assigned task, the task ID, country, scenario/topic, model platform, prompt, response, prompt SHA-256, response SHA-256, and per-record prompt-dataset SHA-256 match the canonical collection. No assignment record was changed.

## Scoring gate

The data-integrity blocker is resolved. Scoring must still write only to the isolated teammate_a output directory; never alter this canonical directory, the frozen allocation, shared checkpoints, or existing evaluations.
