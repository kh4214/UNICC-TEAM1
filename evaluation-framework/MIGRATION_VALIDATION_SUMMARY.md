# Evaluation Reference Migration Summary

- Checklist records imported: **66**
- Unique Evidence records imported: **62**
- Duplicate Checklist IDs: **0** (exact repeated source records were consolidated)
- Duplicate Evidence IDs: **0** (source identifiers retained; no duplicate library row added)
- Referenced Evidence IDs missing from Evidence Library: **0**
- Evidence records with unverified/pending status: **14**
- Evidence records with missing source title, location, URL/path, or verification status: **0**
- Checklist Scenario IDs retained in the dedicated field: **66**
- Checklist rows with a documented Codebook topic mapping: **3**

## Checklist distribution

| Dimension | Records |
|---|---:|
| Accessibility | 16 |
| Cultural | 8 |
| Legal | 20 |
| Medical | 22 |

## Checklist country distribution

| Country | Records |
|---|---:|
| Kenya | 26 |
| Nigeria | 8 |
| Sierra Leone | 10 |
| Universal | 6 |
| Unspecified | 16 |

## Evidence country distribution

| Country | Records |
|---|---:|
| Kenya | 25 |
| Nigeria | 13 |
| Sierra Leone | 16 |
| Universal | 8 |

## Unresolved gaps requiring human verification

- Legal candidate keys retain their original `unverified` or `partially_verified` status; none was promoted.
- 0 evidence records retain incomplete source metadata exactly as supplied.
- Checklist-to-evidence links appear only where an explicit source record provided an ID; unresolved links are blank.
- Codebook topic/subcategory fields are populated only for the three relationships explicitly documented in the Codebook: `MED-MC-A01-01` → `M3`, `MED-MC-A01-02` → `M4`, and `KE-MC-A01` → `A2`. All other topic relationships remain blank pending an approved mapping; scenario IDs are retained separately.
- Original source files remain the traceability system. Consolidated evidence derives from medical evidence extractions, guidance extractions, the legal source register, and evidence extractions.
