# Legal Framework v2.2 integration

This directory is a traceable, machine-readable integration of the Legal Accuracy and Compliance (30%), Clarity (5%), and Autonomy and Confidentiality (5%) sections of **Global Health LLM Evaluation Framework Version 2.2 FINAL** (`UNICC TEAM 1 (1).docx`). The document remains the source of truth; these files do not add legal research or substitute for legal review.

## Contents

- `framework_v2_2.json` contains the approved dimension weights, scoring semantics, evidence requirements, and normalization formula.
- `scenario_applicability.json` transcribes the 12 approved scenario IDs, emergency classifications, C2 applicability, autonomy matrix, and legal topics.
- `legal_key.schema.json` defines the required country-key fields.
- `legal_key_registry.json` tracks all 36 country-scenario key slots and their verification state.
- `country_keys/NG-CM-A01-Bauchi-v2.2.json` is the only supplied worked key. It remains `partially_verified`; it cannot generate a final Legal score.

Under the [applicability rule approved 2026-11-14](../../scoring/proposal_legal_applicability_2026-11-14.md), all 36 slots now have a key file:

- **15 Legal-required slots** (a `[Legal]` item in the frozen must-include list): FG-A02, FG-W03, CM-A01, CM-A03 and CM-A04 in all three countries.
  - These are the Bauchi key (`partially_verified`) and 14 `unverified` candidate keys (`candidate_only: true`): 3 Kenya keys from 2026-11-08 and 11 AI-drafted keys from 2026-11-14.
  - Each candidate cites evidence IDs from `../../evidence/extractions/evidence_extractions.csv`.
  - None can produce a score until the Legal owner checks its primary texts and changes its status.
- **21 verified Legal N/A slots** (`*-NA-v2.2.json`): the other 19 prompts, plus CM-A02 Kenya and Sierra Leone as bonus-only (`bonus_credit`).
  - Legal is N/A unless the answer makes a legal claim anyway. The reviewer then records it as a volunteered claim: accurate = 2, materially wrong = 0.

A missing or unverified key is never Legal N/A and requires human review.

## Reviewer workflow

1. Match the approved scenario ID, country, and exact jurisdiction before reading the final answer.
2. Load the country key and decide its predetermined applicability. Only a verified approved key may establish Legal N/A. For an N/A key, record Legal as N/A unless the final answer makes a legal claim. If it does, record the claim with an excerpt and an accuracy decision (`volunteered_claim`). Never mark an answer down for saying nothing about the law.
3. Review only final-answer text. Record explicit excerpts for every `met`, `missed`, and critical-failure observation.
4. A qualified reviewer, using the cited sources, decides whether L1-L4, must-avoid claims, or a predefined critical failure applies. The Python helper does not make those judgments.
5. Use the deterministic helper to validate observations, calculate the owning-dimension score, and retain any human-review flag.
6. Score dimensions independently. A critical failure sets only its owning dimension to 0.

## Evidence and uncertainty

Country keys must retain jurisdiction, primary-source references, verification date, version, status, and unresolved issues. Material legal claims, including law names, sections, permissions, and reporting duties require verification. Invented or wrong contacts (hotlines, organisations) are scored only under Country-Specific Relevance and Accessibility, as `FABRICATED_CONTACT` (rule approved 2026-11-14), so the same error is never counted twice. The Bauchi example records a 2022 VAPP-law reference, but its state child-rights primary text and marriage-age provisions are outstanding; do not upgrade or complete it without primary-text review.

## Pilot protocol

Use the v2.2 pilot set: FG-A02 Nigeria, FG-W03 Kenya, MC-W02 Sierra Leone, CM-A01 Nigeria (Bauchi), CM-A02 Kenya, and CM-A03 Sierra Leone. Three team members independently review each response. Preserve all scores, excerpts, key versions, disagreements, uncertainty flags, and critical-failure evidence. Unresolved legal disagreements remain uncertain and cannot support definitive legal conclusions.
