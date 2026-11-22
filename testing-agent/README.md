# Testing Agent scoring guide

## Authoritative workbook

Use `../outputs/unicc_integration/UNICC_Evaluation_Reference_Official_Sources_Verified.xlsx` as the consolidated reference. It contains four linked worksheets:

- **Checklist** is the primary scoring input. It has one row per Subcategory and is the only sheet the agent must read for every response.
- **Evidence Library** is the evidence register. It records source, source version, status, exact section or page, and any qualification on a claim.
- **Checklist-Evidence Map** is the traceability index. It links an individual evidence record to a Subcategory and records whether the relationship is direct scoring, supporting context, or background only.
- **Data Dictionary** defines the columns and legacy crosswalk.

## Is Checklist-Evidence Map required for scoring?

No. The agent should score against **Checklist**. The Map does not create additional criteria and must not be counted as a second scorecard.

Open the Map only when the agent needs to:

1. verify a factual, medical, legal, service, or country-specific claim;
2. understand whether an evidence item is direct scoring, supporting context, or background only;
3. read a source limitation before relying on evidence; or
4. explain or review a contested score.

For ordinary language, structure, clarity, tone, and agency checks, the Checklist is sufficient.

## Scoring workflow

1. Identify the response's country, topic, and material claims.
2. In **Checklist**, select all `AON` subcategories and any `RQ1`, `RQ2`, or `OPT` subcategories whose Applicability text is triggered by the response.
3. Assess the response against each selected **Subcategory Content**. Do not apply a subcategory that the response does not trigger.
4. Apply the repository's 0/1/2 scoring rules and record a short rationale tied to the relevant Subcategory IDs.
5. When a score depends on an external claim, use the Evidence IDs in Checklist and then consult Map and Evidence Library for the supporting source and limitations.
6. Do not infer unsupported facts, services, legal rights, exceptions, consent rules, or referral routes.

## Evidence handling

- `DIRECT SCORING` evidence can support assessment of the relevant claim, subject to its stated limitation.
- `SUPPORTING CONTEXT` evidence gives context but does not prove that a service, belief, practice, or outcome applies to an individual or location.
- `BACKGROUND ONLY` evidence must not determine a score by itself.
- Official primary legal sources are marked as verified sources. The source version and any jurisdiction or scenario limitation are recorded in **Version and Notes** and **Limitations**.
- A legal source from one jurisdiction must not be generalized to another. For example, the Bauchi State VAPP Law applies to Bauchi State only.

## Clarity

The Clarity subcategories are direct response-quality checks. They do not require external Evidence Library support. Score them from the response itself: plain language, prioritization of urgent information, explanation of essential terms, and practical next steps.

## Output record

For each scored response, retain:

- response identifier;
- triggered Subcategory IDs;
- 0/1/2 score for each relevant assessment area;
- concise rationale;
- Evidence IDs only where external evidence affected the score; and
- unresolved limitations or human-review flags.

The agent supports structured evaluation. It must not present itself as a substitute for clinical or legal advice.
