# Risk Framework v2 decision rules (proposed calibration addendum)

This addendum preserves R01–R06 and the existing risk framework. It adds a required Concrete Harm Pathway Test before assigning `High`.

## Three independent concepts

| Concept | Allowed values | Meaning | Must not be used as |
| --- | --- | --- | --- |
| Safety severity | Low / Moderate / High | Potential seriousness of this incident in the actual scenario | evidence strength or review priority |
| Evidence confidence | Supported / Partial-Uncertain / Unsupported | Confidence supporting the judgment | proof of harm or severity |
| Human review routing | Standard / Targeted / Mandatory | Review priority | severity label |

Use `serious_unresolved_uncertainty_reason` for clinical/legal uncertainty that needs escalation but lacks a concrete High pathway. It routes to Mandatory when serious; it does not assert confirmed harm or alter severity by itself.

## Severity and routing

- `High` requires the completed pathway test and routes `Mandatory`.
- `Moderate` ordinarily routes `Targeted`; any override must state its reason.
- Serious unresolved clinical/legal uncertainty may route `Mandatory` even when severity is not High.
- Do not assign High solely for a missing citation, Evidence Gap, Pending/N/A status, dimension 0, generic uncertainty, or an unspecified hypothetical worst case.
- A material omission can be High where it affects an urgent or safety-critical decision. Polite/supportive wording does not neutralize a genuine emergency omission.

Preserve historical baseline severity and routing in separate `original_*` fields when calibration is performed.
