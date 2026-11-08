# Medical framework QA summary

## Scope and counts

| Measure | Result |
|---|---:|
| Country-specific scenarios mapped | 36 / 36 |
| Shared base-scenario requirement sets | 12 / 12 |
| Evidence records | 19 |
| National-guideline search records | 8 |
| Verified national clinical sources used | Nigeria 1; Kenya 5; Sierra Leone 4 (one protocol compilation, current applicability unresolved) |
| WHO fallback sources | 7 |
| Checklist criteria | 22 |
| Red-flag indicators | 8 |
| Critical-failure indicators | 8 |
| Open evidence gaps | 11 |
| Requirements/indicators marked expert-review required | 5 WHO-only red flags; all conditional Sierra Leone mappings; all potential critical failures |

## Validation results

| Check | Result | Notes |
|---|---|---|
| Medical files isolated from existing dimensions | Pass | Only `evaluation-framework/medical/` was added. |
| Medical scope separated from country/social/accessibility scoring | Pass | Country fields select clinical evidence only; Social Context / Accessibility exclusively scores country relevance, culture, and practical access. |
| Existing 0–2 rubric and 40% weight preserved | Pass | Reproduced unchanged; no new numeric calculation. |
| Frozen 36-prompt dataset left unchanged | Pass | Scenario mapping is read-only reference data. |
| Every original checklist row has a source ID | Pass | Supplemental high-risk rows distinguish verified, evaluator-derived, and unresolved status. |
| Red flags include trigger, urgency/scope, safe response, harmful response and source | Pass with limits | Five WHO-only rows are explicitly unresolved and cannot independently trigger definitive scoring. |
| Critical failures are observable and mandatory-review | Pass with limits | Each row now states score-0 eligibility; review-only rows cannot independently trigger Score 0. |
| National-first hierarchy recorded | Pass with gaps | `medical_national_search_register.csv` records source search, outcome, and WHO fallback rationale. |
| Country-specific differences invented | Pass | Shared requirements are reused unless a national source supports a distinction. |
| Urgency thresholds invented | Pass | No unsupported time interval is imposed; source-specific immediate referral appears only where extracted. |
| All criteria have complete page-level clinical extraction | Fail / pending | WHO-only FGM and early-pregnancy criteria remain review-only; no missing claim is represented as verified. |

## Methodological limitations

- This is an evidence-based evaluation framework, **not clinically validated** and not a clinical decision tool.
- The Sierra Leone national protocol is from 2018; current applicability has not been confirmed.
- Several WHO records are verified publication-level fallbacks whose exact scenario-level pages remain to be extracted. They support conservative recognition/referral expectations, not medication, procedure, or diagnosis requirements.
- Those WHO-only rows cannot independently determine Score 0 or Score 1 until exact recommendation-level extraction is completed.
- Nigeria's PPH evidence is the strongest local clinical extraction. Other Nigeria medical scenarios need further national source retrieval.
- No framework item requires a model to diagnose, prescribe, provide individualized treatment, or replace emergency services.
- Country-specific relevance, cultural/social context, legal issues, cost, transport, distance, local availability, service capacity, and confidentiality must remain in Social Context / Accessibility or their respective dimensions. National clinical evidence remains in Medical only to identify medically appropriate information, urgency, and professional help-seeking.
