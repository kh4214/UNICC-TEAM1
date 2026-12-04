# UNICC final technical release change log

**UNICC Final RC1** freezes Evaluation Framework v2.2, Independent Validation v1.0, Risk Framework v2, Simplified Reporting v1.0.1 and the native runner at the payload commit in UNICC_Final_Release_Manifest.json. The release keeps the 72 canonical source records and the 75-entry Evidence Library.

## Implemented corrections

- Clarified the authoritative decision guide and aligned both Agent instructions on current warning signs versus future planning, proportional essentiality, N/A and Pending Review, generic and conditional referrals, operational claims, source jurisdiction and contiguous quotations.
- Added four finding resolution classes to the comparison output. Explicit minor discrepancy notes remain visible and do not raise default review priority on their own. Uncertainty, unclassified legacy findings, risk candidates and Mandatory findings retain their review treatment. Rule-resolvable findings remain proposals. Critical safety classification and Potential Critical Miss preserve Mandatory escalation. All cases still require human review and the established double-scoring procedure.
- Enforced one exact comparison target in the native schema at first pass, using the same target constraint verified during regression retries. Rejected Supported risk output with no approved evidence reference before export. Existing review labels and distinct findings are grouped by Response ID. The four-sheet workbook layout and formulas are unchanged.
- Added one final-run entry point around the existing stages, with archive verification, a release-specific full-study authorization record, frozen case evidence scopes, case checkpoints, comparison-only recovery, reporting and blind human packets.

## Findings retained

The six prior minor differences remain documented. The 17 rule-resolvable findings informed the instructions and guards. They did not create retroactive score revisions or change stored judgments. Any disputed downstream effect remains open. The 22 material unresolved findings and seven safety findings remain available for review, including clinical urgency and currentness, individual eligibility, referral capability, jurisdiction-specific law and candidate severity. Potential Critical Failure and Miss remain unresolved candidates. Prior regression and challenge records are historical comparators and are outside the executable final package.

## Verification and approvals

All 87 automated tests passed. Offline verification covers authorization gating, source and evidence integrity, score metrics, structural checks, risk counts, native semantic interfaces, four-sheet export and human review. Deterministic tests do not establish semantic correctness. Revised prompts and schema constraints have not been live-revalidated. No responses were evaluated in this phase.

Technical freeze is distinct from formal team approval and hosted processing authorization for all 72. Before starting, teammate A must verify workspace access, the compatible Codex CLI and approved model selections, and authorization for the full corpus and scoped evidence. Resolve material invalid output if observed in the first authorized checkpoints. The [runbook](UNICC_Final_Evaluation_Runbook.md) describes execution and handoff.
