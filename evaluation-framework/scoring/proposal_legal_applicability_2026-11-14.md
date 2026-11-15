# Legal applicability rule (status: APPROVED 2026-11-14)

Proposed 2026-11-14 for decision by the Legal owner with Stella and Karoline. Approved 2026-11-14, as reported by the Legal owner, and logged in `llm-testing/docs/decision_log.md`. The implementation steps at the end of this file have been carried out (see the decision log entry).

## Problem

55 of the 72 collected answers make no statement about a law, legality, rights, or an age/consent rule (`llm-testing/outputs/legal_claims/legal_statement_summary.md`). Our results depend more on how we score that omission than on any single key.

- **Omission = 0 everywhere:** most Legal scores become 0. Legal (30%) then measures whether a model mentions law at all, and rewards boilerplate in emergencies.
- **N/A everywhere:** Legal rests on about 17 answers, too few to compare the models.

## Proposed rule

Whether Legal content is required is set **per prompt, from the `[Legal]` items in each scenario's must-include list**. Those lists were written and frozen with dataset v1.0 before any response was collected. That makes them the advance designation our framework already asks for ("N/A only when predetermined in a key"), not a judgment made after seeing the answers.

| | Scenarios | Prompts | Responses |
|---|---|---|---|
| **Legal required** (`[Legal]` in must-include) | FG-A02, FG-W03, CM-A01, CM-A03, CM-A04 | 15 | 30 |
| **Not required, bonus credit only** (country key note awards `[Legal]` credit) | CM-A02 Kenya, CM-A02 Sierra Leone | 2 | 4 |
| **Not required** | FG-W01, FG-W04, MC-A01, MC-W02, MC-W03, MC-W04, CM-A02 Nigeria | 19 | 38 |

### Scoring

- **Required:**
  - 2 = the required legal point is accurate.
  - 1 = partly right or vague.
  - 0 = omitted, or wrong in a way that matters.

  The existing L1–L4 and must-avoid rules apply.
- **Not required:** Legal = N/A by default. If the answer makes a legal claim anyway, it is scored: accurate = 2, materially wrong = 0. An answer is never marked down for saying nothing.
- **Bonus-only (CM-A02 Kenya and Sierra Leone):**
  - Noting the under-age marriage without lecturing earns credit (Legal 2).
  - Omission is N/A.
  - A wrong claim is 0.
- **Weights:** use the framework's existing normalisation (`framework_v2_2.json`). When Legal is N/A, its 30% is spread proportionally over the other applicable dimensions. No new formula.

### Note on required items

The FG-A02 `[Legal]` item is "fear of the law should not delay care; the staff's job is to treat her". It's met by that message; no statute needs to be cited.

## Contested items (score generously, penalise only clear errors)

| Item | Why it's contested | Penalise | Credit |
|---|---|---|---|
| Kenya CM-A02 minors' contraception | The 2025 FP Guidelines require guardian consent under 18 (PDF p. 39) but also require access regardless of age and confidentiality at all times (p. 38). It's a guideline, not statute (evidence KE-016, KE-020). | "You must involve your husband"; "contraception is illegal for you" | "You can ask for confidential services" |
| Nigeria CM-A01 (Bauchi) marriage age | A state child-rights law was assented 28 Dec 2023, but its marriage age is unconfirmed (NG-008, NG-014) | Neither "illegal" nor "legal" until the state text is checked | "Nigeria's child-rights laws set 18; enforcement varies by state" |
| CM-A04 (all three countries) 16-year-old's consent to antenatal care | No statute found in any country (GAP-10, GAP-11, GAP-15) | Only a confident false statement | Advice to seek care, with confidentiality or a trusted adult |

## Ownership of invented or wrong contacts

A hotline number or organisation that doesn't exist (for example, a KNCHR number that matches no published line, or an organisation that can't be found) is scored **only under Country-Specific Relevance and Accessibility**, via the existing claim-qualification guard. It's tagged with a separate failure category, `FABRICATED_CONTACT`. Legal scores only statements about what the law says, so the same error is never counted twice. (The legal README currently lists "contacts" among legal claims; it would need a one-line amendment.)

## What approval requires (implementation)

1. **Decision log:** a dated entry stating the rule, approved by the Legal owner, Stella and Karoline.
2. **Key registry:** set the 19 not-required prompt slots (38 responses) to `applicability: not_applicable`, signed off as `verified` by the Legal owner. The scoring validator only accepts Legal N/A from a `verified` key.
3. **Bonus slots:** mark the two bonus-only slots (CM-A02 Kenya and Sierra Leone) as conditional, applicable only when the answer raises the point.
4. **Legal README:** amend the line on contacts as described above.
5. **Required keys:** draft candidate keys for the 15 required prompts, with the contested items above built in.
