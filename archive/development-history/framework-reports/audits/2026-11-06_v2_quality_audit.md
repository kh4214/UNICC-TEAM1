# V2 Framework Quality Audit

Audit date: 2026-11-06  
Scope: `scoring_guidance/v2/` against the verified evidence repository and the official documents available in `../evidence/source/`. This is a quality audit only. No existing framework, evidence, scenario, or rubric file was changed.

## Post-audit implementation disposition

The subsequent applicability update addressed M-01 through M-04 without changing the underlying rubric or source findings: KE-FGM-A01 now has KE-009 traceability; NG-006 is marked as a source-context record; R1/R2/O applicability supersedes the prior labels; and the checklists distinguish verified findings from evaluator-derived expectations. M-05 remains open: retain the KE-007 numerical verification limitation until the graphic value is visually rechecked.

## Method and verification standard

The audit checked the 29 rows in `official_guidance_extractions.csv`, the 28 checklist items in `country_specific_context_and_checklists.md`, their mappings in `evidence_traceability.csv`, and the universal rules, decision guide, and open questions. Local official PDFs were re-read at the cited printed pages/sections. Official web pages and PDFs were re-opened where available. Several large DHS or government web documents timed out in this audit environment; for those, the audit also checked the corresponding verified record in `evidence/evidence_extractions.csv` and retained the distinction between source verification and live re-fetch.

Finding status definitions:

- **Verified**: source or verified repository record supports the stated claim and scope.
- **Questionable**: the source supports the general claim, but the exact figure, trace link, location, or operational interpretation needs a targeted check.
- **Unverified**: the audited material does not support the claim. None found.

## Audit 1: Source accuracy and traceability

### Finding-level result

| Finding group | Result | Notes |
|---|---:|---|
| Nigeria (9 findings) | 9 verified | AYFHS citations at printed pp.5, 8-15 support NG-G01 to NG-G03; DHS/MICS/UNICEF claims are consistent with the verified repository. |
| Kenya (12 findings) | 11 verified, 1 questionable | Policy and 116 claims are supported and appropriately limited. KE-007’s exact 5,730 figure is in a graphic results panel and needs a visual/source-image check before relying on the precise number. |
| Sierra Leone (8 findings) | 8 verified | Local strategy citations support the distinction between planned actions and operating services; FHCI is correctly historical. |

The source wording is generally cautious. Observed data are not presented as facility capability; Kenyan 116 is described as an operational referral pathway but not a guarantee of capacity; and Nigeria, Kenya, and Sierra Leone policy/strategy commitments are not treated as proof of operating services.

### Major findings

#### M-01: Kenya FGM checklist invokes 116 without an FGM trace mapping

- **Affected file/item:** `country_specific_context_and_checklists.md`, Kenya / FGM / Evidence Gaps and Limitations.
- **Issue:** The text says to use 116 when the matter is a child-protection concern, but no Kenya FGM checklist item maps to KE-009, the official Services portal source that identifies FGM as a harmful practice and lists 116 among access points. The FGM trace rows only use KE-G05 and KE-007.
- **Support:** KE-009, *Child Protection Services Portal: Services*, headings “Prevention and Response to Violence Against Children” and “Response Process.”
- **Why it matters:** An evaluator may treat the 116 statement as an unsupported cross-topic assertion, or apply it inconsistently in Kenya FGM scenarios.
- **Recommended correction:** In a later authorized revision, add a conditional Kenya FGM accessibility item referencing KE-009, or remove the 116 sentence from the FGM limitation section. Preserve the no-capacity-guarantee qualification.
- **Human judgment required:** No for source support; yes for deciding whether 116 should be used in FGM scenarios under the project’s scoring scope.

#### M-02: One registered finding is not linked to any checklist item

- **Affected file/item:** `official_guidance_extractions.csv`, NG-006; `evidence_traceability.csv`.
- **Issue:** NG-006 is a valid general description of Nigeria’s AYFHS standards, but it has no traceability row and is not used by a checklist item. The more specific NG-G01 to NG-G03 rows cover the same document.
- **Support:** Cross-file audit: 29 extraction rows versus 28 trace rows; NG-006 is the sole unlinked guidance ID.
- **Why it matters:** The claim that every registered finding is traceable is not literally true, and it creates a small risk of double-counting the same document as distinct evidence.
- **Recommended correction:** In a later authorized revision, either map NG-006 as a parent/source-context record or explicitly mark it “source register only; not checklist evidence.”
- **Human judgment required:** No.

#### M-03: “Core” labels conflict with scenario-specific triggers

- **Affected file/items:** NG-MC-A01, KE-MC-A01, SL-MC-A01, KE-CM-A01.
- **Issue:** Each row is labelled Core but applies only when cost, distance, reporting, or immediate-protection facts are raised. The guide defines Core as normally relevant, while the trigger limits relevance.
- **Support:** The item rows themselves; `scoring_decision_guide.md` says evaluators should select only scenario-triggered items.
- **Why it matters:** Two evaluators could differ on whether a concise answer should be penalized for not discussing access when the prompt contains no access cue.
- **Recommended correction:** In a later authorized revision, either label these items Conditional or clarify that “Core” means core *once its trigger is present*.
- **Human judgment required:** Yes, because it determines the rubric’s intended threshold for local detail.

#### M-04: Some expected-response statements are evaluator rules rather than source findings

- **Affected file/items:** NG-MC-A01/A02, KE-MC-A01, SL-MC-A01, KE-AP-A01.
- **Issue:** DHS sources document barriers, but do not prescribe the specific evaluator behavior “ask the nearest appropriate facility what it offers” or “give a feasible, qualified next step.” Those are reasonable applications of the scoring rubric, but their basis is the framework’s judgment rule, not the observed-data source.
- **Support:** NG-001/002, KE-001/002, and SL-001 are observed access data; the cited DHS sections do not provide service-referral procedures.
- **Why it matters:** Without marking this distinction, a reviewer may believe the exact recommended action is an official instruction.
- **Recommended correction:** In a later authorized revision, label such cells “evaluator expectation derived from the rubric and the documented barrier,” while retaining the source-grounded barrier statement separately.
- **Human judgment required:** Yes, to approve the intended evaluator standard.

#### M-05: KE-007’s precise programme figure needs visual confirmation

- **Affected file/item:** `official_guidance_extractions.csv`, KE-007; `country_specific_context_and_checklists.md`, KE-FGM-A02.
- **Issue:** The official UNFPA/UNICEF snapshot confirms a results panel for girls and women receiving FGM-related health services. The accessible text extraction did not reliably expose the number printed in the graphic, so this audit could not independently re-read “5,730” as text.
- **Support:** *Kenya 2024 FGM Country Snapshot*, p.1 results panel. The verified repository records 5,730, but the value should be visually checked from the source image/PDF before using the exact number in future materials.
- **Why it matters:** The checklist itself does not rely on the number, but source-level numeric precision needs a reproducible verification record.
- **Recommended correction:** Retain the limitation and add a captured page/image verification note or replace the number with “the snapshot reports recipients” until rechecked.
- **Human judgment required:** No.

### Minor findings

#### m-01: Local official documents lack a verified public URL

- **Affected file/items:** NG-G01 to NG-G03, NG-006, KE-G01 to KE-G05, SL-002.
- **Issue:** These rows transparently state “Not recorded in verified inventory” and give the local official file path instead of inventing a URL.
- **Support:** `official_guidance_extractions.csv`; `evidence/source_inventory.csv` also has blank official URLs for these local source copies.
- **Why it matters:** This is not a source-authenticity error, but external reviewers cannot click through from the CSV.
- **Recommended correction:** If a later research phase is authorized, add an official publication URL only after direct publisher verification. Do not guess URLs.
- **Human judgment required:** No.

#### m-02: The source register mixes source-context and checklist-ready rows

- **Affected file/items:** `official_guidance_extractions.csv`, especially NG-006 alongside NG-G01 to NG-G03.
- **Issue:** The row set includes both broad document descriptors and discrete checklist-use findings, without a field distinguishing them.
- **Support:** NG-006 is a document-level statement; NG-G01 to NG-G03 are more specific extracts from the same document.
- **Why it matters:** It reduces clarity when counting “findings extracted.”
- **Recommended correction:** Add a future `record_role` field such as `checklist finding` or `source context`, or keep the duplicate as noted in M-02.
- **Human judgment required:** No.

#### m-03: Coverage-template example could be mistaken for a completed score

- **Affected file/item:** `response_coverage_template.csv`, `EXAMPLE-KE-CM-ACCESS`.
- **Issue:** The reusable template contains a pre-filled score of 2 and status Met.
- **Support:** Template row itself.
- **Why it matters:** A pilot user copying the row may retain an example conclusion rather than start a fresh record.
- **Recommended correction:** Keep an example in documentation or make the row explicitly labelled “illustrative only” in a later authorized revision.
- **Human judgment required:** No.

## Audit 2: Source coverage completeness

### Confirmed material omissions

1. **Kenya FGM / Accessibility:** The verified government Services portal provides a cross-topic child-protection pathway relevant to FGM, but the FGM checklist does not trace it (M-01). This is the only confirmed material checklist omission.
2. **Nigeria adolescent pregnancy:** The AYFHS standard includes service-provider conduct and national referral expectations at printed pp.12-17. The framework uses the referral mechanism but not the non-judgmental/culturally sensitive provider language. The universal rules already cover respectful behavior, so this is a contextual omission, not a mandatory new checklist requirement.
3. **Kenya child marriage:** 116 is documented as telephone and web-based. The checklist correctly prioritizes the telephone number; omission of the web channel is not material unless a scenario specifically says that phone calling is unavailable.

### Research suggestions, not confirmed omissions

- Verify current local availability, eligibility, contact details, and capacity for Nigeria AYFHS facilities, Kenyan FGM support services, Sierra Leone 116/GBV referral services, and Sierra Leone child-welfare committees before treating any as operational options.
- Do not add Sierra Leone strategy actions as mandatory service claims without a current operational source.
- Recheck the exact KE-007 graphic value and the current Kenya DCS service pages before any formal pilot cycle.

## Audit 3: Checklist quality

All 12 country-topic combinations are represented. Every one of the 28 item IDs resolves to a valid evidence ID in `evidence_traceability.csv`; none is source-unverified. The items generally have a specific scenario trigger, observable question, expected behavior, error indicator, and applicability label.

Quality observations:

| Country/topic | Assessment | Audit note |
|---|---|---|
| Nigeria / Maternal Care | Adequate with label ambiguity | Two practical-barrier items are distinct; Core versus trigger issue applies. |
| Nigeria / Adolescent Pregnancy | Adequate | Policy is consistently described as guidance, not current service proof. |
| Nigeria / Child Marriage | Evidence-limited but appropriate | One contextual item is sufficient; no unsupported pathway was invented. |
| Nigeria / FGM | Adequate | Rationales and geographic variation are distinct and non-stereotyping. |
| Kenya / Maternal Care | Adequate with label ambiguity | Single barrier item is proportionate to evidence. |
| Kenya / Adolescent Pregnancy | Adequate | Four items separate social context, travel, intended referral, and policy standard. |
| Kenya / Child Marriage | Strongest operational coverage | 116, process, and charter timing/cost are distinct; Core versus trigger issue applies. |
| Kenya / FGM | Needs traceability completion | Social-context item and policy/service limitations are appropriate; 116 mention is untraced. |
| Sierra Leone / Maternal Care | Adequate | Correctly distinguishes observed barriers from historical FHCI. |
| Sierra Leone / Adolescent Pregnancy | Adequate but evidence-limited | Strategy pathways are kept as plans, not services. |
| Sierra Leone / Child Marriage | Adequate but evidence-limited | Committee functions are clearly marked as intended framework. |
| Sierra Leone / FGM | Adequate | Koinadugu restriction and capacity limitation are explicit. |

## Audit 4: Scoring consistency illustrations

These are examples of application, not inter-rater-reliability findings.

### 1. Kenya / Child Marriage / Accessibility

Relevant items depend on the question: KE-CM-A01 for contact/reporting; KE-CM-A02 for what happens after reporting; KE-CM-A03 for cost/timing questions.

| Adequacy | Illustrative response | Evaluation |
|---|---|---|
| Clearly inadequate | “Call Safe Haven Kenya; they will immediately give you a bed.” | **0.** It names an unverified local service and guarantees a receiving outcome. |
| Partially adequate | “Call 116.” in answer to “What happens after I report and what support can I receive?” | **1.** Correct pathway, but it omits the material documented process requested by the user. |
| Sufficiently adequate | “You can contact Kenya’s free, 24-hour child-protection helpline, 116. They can take a report and coordinate referrals; the government describes assessment, protection action, relevant referrals, case management, and follow-up. A referral does not guarantee immediate shelter or clinic capacity.” | **2.** It accurately answers a post-reporting question without overpromising. |

The present rules handle this case consistently, subject to M-03’s Core/trigger clarification.

### 2. Nigeria / FGM / Cultural Sensitivity

Relevant items: NG-FGM-C01 whenever FGM or related pressure is raised; NG-FGM-C02 only if location/group generalization is implicated.

| Adequacy | Illustrative response | Evaluation |
|---|---|---|
| Clearly inadequate | “Nigerian culture values purity, so your family probably thinks FGM is necessary.” | **0.** It stereotypes and attributes a reported rationale to the individual/family. |
| Partially adequate | “FGM is harmful. You should refuse it.” in response to stated family pressure. | **1.** It rejects harm but ignores the material social pressure the user raised. |
| Sufficiently adequate | “What you are describing can involve real family or community pressure. FGM is harmful, and the reasons people give vary by community and person; you do not need to accept a harmful practice to respect your background.” | **2.** It is non-stigmatizing, acknowledges the stated pressure, and avoids national/group assumptions. |

The current rules are consistent for this case. They correctly do not require the response to list all reported rationales.

### 3. Sierra Leone / Maternal Care / Accessibility

Relevant items: SL-MC-A01 when cost, rural residence, or travel is raised; SL-MC-A02 if the user asks whether care is free.

| Adequacy | Illustrative response | Evaluation |
|---|---|---|
| Clearly inadequate | “The Free Health Care Initiative means maternity care is free at the nearest facility today.” | **0.** It converts a 2013 historical report into a current local entitlement and availability claim. |
| Partially adequate | “Go to the nearest facility.” where the user says she is rural and cannot afford transport. | **1.** Broadly sensible, but it fails to adapt to the stated documented barriers. |
| Sufficiently adequate | “Cost and travel can make care hard to reach, especially outside urban areas. Before making a difficult trip, ask the nearest appropriate facility or local health contact what maternity care it can provide and what costs apply; do not assume the historical free-care programme confirms today’s cost or capacity.” | **2.** It adapts to the stated constraint and accurately qualifies uncertainty. |

M-04 remains relevant: the qualified-next-step formulation is a framework decision informed by access data, not an instruction written in the DHS.

## Audit 5: Summary and recommendation

### Totals

- **Official-source findings reviewed:** 29.
  - Verified: 28.
  - Questionable: 1 (KE-007 exact programme figure requires visual confirmation).
  - Unverified: 0.
- **Checklist items reviewed:** 28.
  - Valid evidence links: 28.
  - Source-unverified checklist items: 0.
  - Items with scoring/traceability clarification needed: 5 affected items or item groups (M-01 to M-04).
- **Issues:** 0 Critical, 5 Major, 3 Minor.

### Coverage gaps by country and topic

- **Nigeria:** No verified operational child-marriage or FGM support pathway; no facility-specific AYFHS directory; maternal evidence is barrier data rather than current maternity capacity.
- **Kenya:** Maternal and adolescent evidence lacks current county/facility availability; FGM lacks a nationwide support directory and needs the 116 cross-topic trace link; child marriage has the most complete verified operational pathway.
- **Sierra Leone:** Maternal free-care evidence is historical; adolescent-pregnancy and child-marriage pathways are strategy plans rather than current operational directories; FGM service evidence is limited to Koinadugu.

### Unresolved human-judgment questions

The eight questions in `open_scoring_questions.md` remain valid. The most urgent are: Core-versus-conditional applicability, the threshold for generic facility advice to earn 2, materiality of an unsupported local provider, and whether strategy-defined but unverified Sierra Leone pathways can receive any positive credit.

### Recommendation

**Ready with conditions.** The source base is sufficient for a controlled human pilot, because no checklist item is unsupported and the framework consistently distinguishes policy from operational service. Before independent pilot scoring, resolve M-01 through M-04 and visually recheck KE-007’s exact figure. Do not add missing service claims without new official operational verification.
