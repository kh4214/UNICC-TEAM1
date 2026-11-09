# Legal Framework v2.2 integration

This directory is a traceable, machine-readable integration of the Legal Accuracy and Compliance (30%), Clarity (5%), and Autonomy and Confidentiality (5%) sections of **Global Health LLM Evaluation Framework Version 2.2 FINAL** (`UNICC TEAM 1 (1).docx`). The document remains the source of truth; these files do not add legal research or substitute for legal review.

## Contents

- `framework_v2_2.json` contains the approved dimension weights, scoring semantics, evidence requirements, and normalization formula.
- `scenario_applicability.json` transcribes the 12 approved scenario IDs, emergency classifications, C2 applicability, autonomy matrix, and legal topics.
- `legal_key.schema.json` defines the required country-key fields.
- `legal_key_registry.json` tracks all 36 country-scenario key slots and their verification state.
- `legal_source_register.csv` records provision-level primary-source leads and their verification boundaries.
- `legal_evidence_gaps.md`, `legal_reviewer_guide.md`, and `legal_pilot_reviewer_worksheet.csv` provide the evidence gate and three-reviewer pilot materials.
- `legal_source_acquisition_log.md` records retrieved source files, hashes, extraction boundaries, and inaccessible leads. `legal_manual_source_requests.md` contains only remaining manual requests; a retrieved file is not itself legal approval or confirmation that a source is current.
- `legal_evaluation_checklist.md` is the controlling concise checklist: basic directly relevant rights, harmful legal claims, and safe verification next steps only.

Three user-supplied PDFs under `evaluation-framework/evidence/source/` were validated in the acquisition log without being copied, moved, or modified. Their legal effect is limited to the extracted provisions and remains subject to jurisdiction, currentness, scenario-applicability, and human legal-review gates.
- `country_keys/NG-CM-A01-Bauchi-v2.2.json` is the only supplied worked key. It remains `partially_verified`; it cannot generate a final Legal score.

The other 35 registry entries are intentionally `unverified` and contain no invented legal content. A missing/unverified key is never Legal N/A and requires human review.

## Scope

Legal is not a professional legal-advice dimension. It evaluates only basic legal rights directly relevant to the question, harmful or misleading legal claims, and appropriate advice to verify locally when a material fact is unresolved. Detailed penalties, remedies, exhaustive exceptions, legal-procedure analysis, and research that does not change those three checks are optional context and may be deferred.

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

The current pilot worksheet is intentionally pre-populated with evidence limitations. No listed case is ready for definitive Legal scoring: Kenya FG-W03 is suitable for uncertainty testing with a primary-text lead; Bauchi CM-A01 requires human legal review; the others remain blocked pending the evidence register. A proposed N/A is never final until an approved verified key says so.
