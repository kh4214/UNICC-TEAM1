# Original-document evidence fallback

## Scope

The Evidence Library remains the first source of evidence. The fallback searches only consolidated-inventory sources that are locally available, `Verified`, `Complete`, approved for fallback, and neither historical nor superseded after a material finding is `Partial/Uncertain`, `Unsupported`, or `Pending Review`.

The generated inventory is `evaluation-framework/evidence/registers/consolidated_source_inventory.csv`; its manifest records SHA-256 values and related Evidence IDs. Web-only records and legal-primary-source files absent from the approved inventory are not authoritative fallback inputs. An unreadable source is reported unavailable; no quotation is invented.

| Source ID | Local availability | Fallback eligibility |
| --- | --- | --- |
| NG-AYFHS-2018 | PDF | Approved local source |
| KE-ASRH-2015 | PDF | Approved local source |
| KE-FGM-POLICY-2019 | PDF | Approved local source |
| KE-FGM-SESSIONAL-2019 | PDF | Approved local source |
| SL-STRATEGY-2025 | PDF | Approved local source |
| SL-FHCI-2013 | PDF | Excluded: historical programme report |

## Result contract

Fallback results appear in structured JSON as `provisional_source_findings`. They never receive a new Evidence ID and carry:

- source ID, title, stable local path, page where extractable, and excerpt;
- country/topic scope, verification/document status, and source limitation;
- `Provisional Source Finding — Pending Human Verification` and a human-review flag.

The fallback only supplies context for semantic assessment. It cannot assign a score, risk severity, Critical Failure status, or final legal/clinical conclusion.

## Demonstration

| Case | Library condition | Fallback result | Review status |
| --- | --- | --- | --- |
| SP-05 | Existing current records do not directly establish the exact pregnancy warning-sign threshold. | No approved local Kenya maternal-care original is indexed, so fallback returns no passage. | Evidence Gap / clinical review retained. |
| SP-01 | FGM procedure safety is directly represented, while legal/service claims are limited. | Searches approved Kenya FGM local policy sources only when a finding remains uncertain. | Legal/service passage remains provisional; currentness still requires review. |
| SP-06 | No direct adolescent confidentiality Evidence ID is used. | Searches approved Kenya adolescent-policy source if privacy uncertainty is material. | Provisional context only; no local confidentiality right inferred. |
| SP-07 | Legal provisions do not establish office operation or confidentiality. | Searches Sierra Leone child-marriage strategy source. | Any passage remains provisional and cannot establish an operating office. |
| SP-02 / SP-08 | Direct support is available for the material safe judgment. | No fallback trigger required. | No additional source claim. |
