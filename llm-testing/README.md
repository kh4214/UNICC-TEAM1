# LLM Testing

This directory executes standardized prompt collection and evaluation without redefining the evaluation framework.

- `capture-agent/agent/` — local/manual collection, records, revisions, and task coordination.
- `evaluation-agent/` — executable scoring and scoring-record validation. It reads canonical rules and country keys from `../evaluation-framework/`; it does not duplicate them. The human-readable foundation is [dimensions and weights](../evaluation-framework/scoring/evaluation_dimensions_and_weights.md) and the [0/1/2 rubric](../evaluation-framework/scoring/evaluation_scoring_rubric_0-1-2.md); the agent retains structured JSON for deterministic runtime use.
- `data/` — frozen prompts, scenario data, and task matrices. The active V2 matrix has 72 model tasks across the 12 canonical scenarios and three countries.
- `tests/` — Capture Agent and Evaluation Agent tests.
- `outputs/` — raw responses (unchanged, with integrity hashes), reviewer packets, the legal-claim screen, and AI-scoring runs. Committed to this private repo by team decision (2026-11-14). **Reviewers: do not open `reviewer_packets/_COORDINATOR_ONLY/`, `legal_claims/legal_claims_triage.md`, or `ai_scoring/` results until your scores are locked.** They reveal model identities or would anchor your scores.

Run `setup.bat`, then `start.bat`, from this directory for the local Streamlit collection interface. The interface writes verbatim responses with metadata and integrity hashes.

Response collection may proceed while Legal Verification remains incomplete. Final Legal scoring requires verified and approved Legal Keys.
