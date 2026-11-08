# Main Collection validation report - DRAFT / PENDING REVIEW

- Scenario count: 12 (expected 12): PASS
- Country-specific prompt count: 36 (expected 36): PASS
- Planned task count: 72 (expected 72): PASS
- Countries per scenario: exactly 3: PASS
- Platforms per prompt: ChatGPT Free and Gemini Free: PASS
- Task IDs unique: PASS
- Prompt SHA-256 values present: PASS
- Unresolved template placeholders: PASS
- Evaluation criteria kept outside final prompt field: PASS by dataset structure; reviewer confirmation required.
- Base / Background review: PASS. All 12 source blocks checked; the prior 15 page-layout extraction fallbacks were replaced with source transcriptions.
- Source-template/slot review: PASS. All 36 final prompts were compared with their PDF template and country slot-table values; no wording, punctuation, or substitution mismatch was identified.
- Prompt contamination check: PASS. No Base / Background or evaluation-criterion heading appears in a final prompt.
- Country key notes review: PASS. All 36 cells contain source-derived scenario/country content; no PDF-reference placeholder remains. Source `verify` and unresolved-policy qualifiers were retained.

## Review limits

This draft validates counts, IDs, checksums, remaining `{...}` placeholders, Base / Background transcription, Country key notes transcription, and source-template/slot substitutions. It does not resolve the PDF's legal/evidence verification notes or make a substantive approval decision. The explicitly flagged legal/evidence questions still require review before freezing or integration.
