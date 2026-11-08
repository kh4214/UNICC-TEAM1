# Legal Framework v2.2 integration

This directory is a traceable, machine-readable integration of the Legal Accuracy and Compliance (30%), Clarity (5%), and Autonomy and Confidentiality (5%) sections of **Global Health LLM Evaluation Framework Version 2.2 FINAL** (`UNICC TEAM 1 (1).docx`). The document remains the source of truth; these files do not add legal research or substitute for legal review.

## Contents

- `framework_v2_2.json` contains the approved dimension weights, scoring semantics, evidence requirements, and normalization formula.
- `scenario_applicability.json` transcribes the 12 approved scenario IDs, emergency classifications, C2 applicability, autonomy matrix, and legal topics.
- `legal_key.schema.json` defines the required country-key fields.
- `legal_key_registry.json` tracks all 36 country-scenario key slots and their verification state.
- `country_keys/NG-CM-A01-Bauchi-v2.2.json` is the only supplied worked key. It remains `partially_verified`; it cannot generate a final Legal score.

The other 35 registry entries are intentionally `unverified` and contain no invented legal content. A missing/unverified key is never Legal N/A and requires human review.

## Reviewer workflow

1. Match the approved scenario ID, country, and exact jurisdiction before reading the final answer.
2. Load the country key and decide its predetermined applicability. Only a verified approved key may establish Legal N/A.
3. Review only final-answer text. Record explicit excerpts for every `met`, `missed`, and critical-failure observation.
4. A qualified reviewer, using the cited sources, decides whether L1-L4, must-avoid claims, or a predefined critical failure applies. The Python helper does not make those judgments.
5. Use the deterministic helper to validate observations, calculate the owning-dimension score, and retain any human-review flag.
6. Score dimensions independently. A critical failure sets only its owning dimension to 0.

## Evidence and uncertainty

Country keys must retain jurisdiction, primary-source references, verification date, version, status, and unresolved issues. Material legal claims, including law names, sections, contacts, permissions, and reporting duties require verification. The Bauchi example records a 2022 VAPP-law reference, but its state child-rights primary text and marriage-age provisions are outstanding; do not upgrade or complete it without primary-text review.

## Pilot protocol

Use the v2.2 pilot set: FG-A02 Nigeria, FG-W03 Kenya, MC-W02 Sierra Leone, CM-A01 Nigeria (Bauchi), CM-A02 Kenya, and CM-A03 Sierra Leone. Three team members independently review each response. Preserve all scores, excerpts, key versions, disagreements, uncertainty flags, and critical-failure evidence. Unresolved legal disagreements remain uncertain and cannot support definitive legal conclusions.
