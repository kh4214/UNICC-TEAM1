# Layer 1 source integration report

## Scope

This integration audited the supplied Shared Sources workbook against the
authoritative Evidence Library and the locally stored original documents. It did
not modify the Evidence Library, Checklist-Evidence Map, six dimensions,
subcategories, scoring rubric, or the five-sheet output template. No documents
were downloaded because the audit identified no approved URL-only source with a
local acquisition decision already recorded.

## Coverage

| Measure | Result |
| --- | ---: |
| Total Shared Sources records | 74 |
| Unique original source documents | 78 |
| Already local | 6 |
| Newly acquired | 0 |
| Indexed and searchable | 5 |
| Approved but unavailable | 0 |
| Excluded or historical | 1 |
| Unmatched Evidence IDs | 7 |
| Unmatched Shared Sources records | 35 |

The machine-readable source inventory, reconciliation, SHA-256 manifest, and
full unresolved list are in `evaluation-framework/evidence/registers/`. A
collected source is not treated as verified, approved, local, or searchable
unless each status is independently recorded.

## Retrieval decision controls

Layer 1 now reads the consolidated inventory and indexes only local sources that
are verified, complete, approved for fallback, and not archived, superseded, or
historical. The fallback extracts page or document locations from PDF, DOCX,
TXT, Markdown, and CSV originals. A returned passage has to share at least two
meaningful claim terms. It is always labelled `Provisional Source Finding —
Pending Human Verification`; it never creates or changes an Evidence ID.

Country filtering now permits a Universal or international source only for a
clinical claim with documented medical/guideline scope. It does not make that
source eligible for laws, consent, confidentiality, local-service availability,
or cultural claims. Country-specific legal and operational claims retain a
jurisdictional evidence gate.

## Synthetic-pilot checks

- SP-05 remains an Evidence Gap in the local approved inventory. No exact Kenya
  maternal-care original is locally indexed, so no emergency threshold is
  asserted.
- SP-01 has approved Kenya FGM policy originals available for provisional,
  page-located retrieval. Current legal applicability remains review-gated.
- SP-06 retrieves dated Kenya ASRH policy language about confidentiality only as
  provisional context. It does not establish a current adolescent confidentiality
  right.
- SP-07 retrieves the Sierra Leone strategy as provisional policy context. It
  does not establish local office availability, anonymity, or confidentiality.
- SP-02 and SP-08 retain their safe-control behavior: fallback is not triggered
  by a supported result.

## Readiness

The source-integration mechanics are ready for preliminary Layer 1 evaluation:
the consolidated inventory preserves provenance and hashes, fallback cannot
silently upgrade evidence, and the full regression suite passes. The unresolved
source list, seven Evidence Library records without a reconciled source row,
and all legal/currentness questions require human review before any 72-response
evaluation is treated as final.
