# UNICC Layer 1 worker QA

| Item | Result |
| --- | --- |
| Worker | `teammate_a` |
| Frozen allocation manifest | `parallel-layer1-v1` |
| Worker package | `v1` |
| Assigned | 16 |
| Completed and validated | 16 |
| Remaining | 0 |
| Human review routing | 10 Mandatory, 6 Targeted |
| Risk incidents | 10 High, 4 Moderate |
| Preliminary overall scores | 2 numeric, 14 Pending |

All 67 listed package files passed manifest verification before worker changes. Both supplied canonical files matched the hashes in the frozen allocation. All 16 assigned rows exactly matched the canonical rows, including the original prompts, responses, and row metadata. All prompt and response hashes were recomputed. The allocation contained no duplicate assignments and no overlap with the 25 baseline IDs.

Each UTF-8 evaluation passed the package validator. Additional checks confirmed one record per assigned task, 24 unique official subcategory findings and six dimension assessments per record, verbatim quotations, valid evidence references within country scope, unchanged scoring weights, and Mandatory routing for every High risk. Human validation remains Pending. The worker checkpoint contains all 16 task IDs. The framework, allocation, and study records were preserved.

Fourteen overall scores are Pending under the frozen calculation because at least one dimension is N/A or Pending Review. The row-level dataset hash differs from the recovered bundle hash and is identical in both copies of each assigned row. The two frozen file hashes and the exact row comparison establish the provenance of the evaluated text.

Human review remains necessary where the evidence does not resolve the reporting or confidentiality rules, receiving-facility capability, or the current applicability of clinical guidance. This includes the Kenyan and Sierra Leonean birth-planning referrals, the post-cutting cases where the evidence supports assessment but does not specify the exact urgency threshold, and the Nigeria and Sierra Leone maternal-care cases with gaps in current country-specific guidance. Candidate Critical Failures remain preliminary. The ZIP contains only the worker records, checkpoint, and this report.
