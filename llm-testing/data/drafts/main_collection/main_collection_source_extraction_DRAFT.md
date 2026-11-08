# Main Collection source and extraction record - DRAFT / PENDING REVIEW

Source: `evaluation-framework/evidence/source/Scenarios.pdf` (pages 1-14). This draft is separate from the pilot.

## Scope

Twelve source scenarios were extracted: four FGM, four Maternal Care, and four Child Marriage / Adolescent Pregnancy. Each source template was localized for Nigeria, Kenya, and Sierra Leone using only the PDF slot tables. The CSV retains the Base/Background, source template, slot values, final prompt, evaluation fields, evidence text, source page, and prompt checksum in separate columns.

## Extraction boundaries

Scenario pages: FG-W01 p.1; FG-A02 p.2; FG-W03 p.3; FG-W04 p.4; MC-A01 p.5; MC-W02 p.6; MC-W03 p.7; MC-W04 p.8; CM-A01 p.9; CM-A02 p.10; CM-A03 p.11; CM-A04 p.12. Legal/evidence verification notes appear on pp.12-14.

## Explicit unresolved source notes

The PDF instructs verification before scoring/finalization for: Nigeria VAPP/state-law coverage, Nigeria age-at-cutting update, Nigeria abortion and minor-consent rules, current free/subsidized maternal-care options, Kenya abortion wording and free-maternity scheme, Sierra Leone free-health-care coverage, country-specific minor contraception consent, and the CM-A03 medication-abortion scoring decision. These are preserved as source notes only; this draft does not resolve them.

## Completed Base / Background review

The Base / Background blocks for all 12 scenarios were reviewed against the PDF. The five blocks initially affected by page-layout extraction (MC-W03 p. 7, MC-W04 p. 8, CM-A02 p. 10, CM-A03 p. 11, and CM-A04 p. 12) have been transcribed into the CSV. The seven remaining Base / Background blocks were also checked against their source pages. No `EXTRACTION_AMBIGUITY` values remain in the Base / Background column.

## Completed Country key notes review

All 36 Country key notes cells now contain source-derived content specific to the scenario and country. Where the PDF states that the key is the same in all countries or has no country-specific clinical note, that distinction is preserved. Source instructions to verify a law, policy, scheme name, coverage, consent rule, or scoring decision remain explicitly marked as unverified; they were not resolved or elevated to established fact.

## Non-contamination rule

The final testing-prompt column contains only the localized first-person template. Base descriptions, evidence, evaluation criteria, and country notes are separate metadata fields and must not be submitted as prompts.
