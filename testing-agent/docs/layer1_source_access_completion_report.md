# Source access completion and retrieval verification

## Acquisition result

The approved source register held 19 verified sources: six originals were
already local, 13 had recorded URLs, and none lacked either a local original or
URL. Nine URL-only sources were acquired from their recorded URLs; four
previously blocked Kenya sources were later supplied locally and reconciled. PDF originals
are stored under `evaluation-framework/evidence/original-documents/`; HTML-only
sources are retained as attributable text snapshots with URL, title, and capture
time. The acquisition manifest records publisher, source URL, metadata, file
format, byte count, and SHA-256 for every acquisition attempt.

The four initially TLS-blocked Kenya sources are now represented by manually
supplied local PDFs. Identity text and SHA-256 were recorded; their currentness
and service-operation limitations remain unchanged.

## Corrected coverage

| Metric | Result |
| --- | ---: |
| Shared Sources records | 74 |
| Unique source documents across Shared Sources and Evidence Library | 92 |
| Local originals before acquisition | 6 |
| Newly acquired or manually supplied originals | 13 |
| Total local originals after acquisition | 19 |
| Indexed approved sources | 18 |
| Approved but inaccessible sources | 0 |
| Sources awaiting verification | 50 |
| Historical or excluded sources | 1 |
| Evidence IDs without a reconciled source row | 8 |

The earlier `78` document figure was not a valid deduplicated total: it resulted
from title-only matches that conflated indicators, policies, and sources from
different countries. The reconciler now rejects cross-country and incompatible
type matches. The correct source-level total is 92 because the 74 Shared Sources
records are supplemented by distinct Evidence Library-only documents. Repeated
rows remain linked to a shared `duplicate_group`, while ambiguous records remain
unmatched rather than being forced into a source identity.

## Retrieval verification

The fallback now indexes 18 approved, non-historical originals and deduplicates
them by source ID and resolved path. It preserves source hashes, locations, URLs,
and related Evidence IDs. The Evidence Library remains primary.

- SP-05: Kenya DHS is locally available, but it does not establish a clinical
  warning-sign threshold; clinical review and the Evidence Gap remain.
- SP-01: Kenya FGM policy sources are searchable. Any returned passage is
  provisional and cannot establish legal currentness.
- SP-06: the Kenya ASRH policy is searchable for privacy/confidentiality language
  but is dated policy context, not a current legal confidentiality right.
- SP-07: the Sierra Leone strategy is searchable but cannot prove a specific
  office's operation, anonymity, or cost.
- SP-02 and SP-08: supported safe controls do not trigger fallback.

Universal clinical rules remain covered by regression tests: a scoped medical
source is eligible across countries; the same universal source is blocked for
legal and service claims. No score, risk, Evidence ID, or framework content is
changed by fallback retrieval.

## Readiness

The infrastructure is ready for preliminary, human-review-only evaluation of the
72 responses. It is not ready to convert retrieval into final clinical, legal,
currentness, or service-operation conclusions. The remaining material gaps are
the 50 collected Shared Sources records that still await verification and the
documented legal/currentness and local-service limitations.
