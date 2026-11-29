# Deterministic parallel-results integration

Run this procedure only after every worker returns their isolated output directory.

1. Read the frozen `task_allocation_manifest.json`; reject a result unless its Task ID is assigned to the submitting worker.
2. For every candidate JSON, parse UTF-8, require exactly 24 `subcategory_findings` and six `dimension_scores`, and compare `response_id`, scenario hash, and response hash to the canonical dataset.
3. Validate every Evidence ID against the frozen Evidence Library; require only Moderate/High R01–R06 risks and verify routing is consistent with high-risk findings.
4. Reject duplicate Task IDs, conflicting hashes, invalid schema, assignments owned by another worker, or output outside `parallel-evaluation/<worker>/individual/`.
5. Create a sorted import list by canonical task order. Copy only accepted records atomically into the central `codex-evaluations/individual/` directory and rebuild its derived completed-ID tracker from validated central records; never overwrite an existing validated record.
6. Re-run the central compact validator. Confirm 72 unique IDs, 1,728 findings, 36 DeepSeek and 36 Llama responses, validated evidence provenance, and review routing.
7. Only then run the existing five-sheet workbook exporter and its integrity QA. Keep all human validation statuses Pending.
