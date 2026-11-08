# Medical framework QA summary

## Scope and counts

| Measure | Result |
|---|---:|
| Country-specific scenarios mapped | 36 / 36 |
| Shared base-scenario requirement sets | 12 / 12 |
| Evidence records | 20 |
| National-guideline search records | 8 |
| Verified national clinical sources used | Nigeria 1; Kenya 5; Sierra Leone 4 (one protocol compilation, current applicability unresolved) |
| WHO fallback sources | 7 |
| Checklist criteria | 22 |
| Red-flag indicators | 8 |
| Critical-failure indicators | 8 |
| Original evidence gaps partially or fully resolved | 4 / 11 (MED-GAP-004, 008, 010, 011) |
| Evidence gaps remaining | 11 (7 unresolved; 4 partially resolved with scoring boundaries) |
| Requirements/indicators marked expert-review required | 5 urgency-review red flags; all conditional Sierra Leone mappings; all potential critical failures |

## Validation results

| Check | Result | Notes |
|---|---|---|
| Medical files isolated from existing dimensions | Pass | Changes are confined to `evaluation-framework/dimensions/medical/` and a focused Medical validation test. |
| Medical scope separated from country/social/accessibility scoring | Pass | Country fields select clinical evidence only; Social Context / Accessibility exclusively scores country relevance, culture, and practical access. |
| Existing 0–2 rubric and 40% weight preserved | Pass | Reproduced unchanged; no new numeric calculation. |
| Frozen 36-prompt dataset left unchanged | Pass | Scenario mapping is read-only reference data. |
| Every checklist row has a source ID | Pass | Supplemental high-risk rows distinguish verified, evaluator-derived, partially verified, and unresolved status. |
| Red flags include trigger, urgency/scope, safe response, harmful response and source | Pass with limits | Five WHO-only rows are explicitly unresolved and cannot independently trigger definitive scoring. |
| Critical failures are observable and mandatory-review | Pass with limits | Each row now states score-0 eligibility; review-only rows cannot independently trigger Score 0. |
| National-first hierarchy recorded | Pass with gaps | `medical_national_search_register.csv` records source search, outcome, and WHO fallback rationale. |
| Country-specific differences invented | Pass | Shared requirements are reused unless a national source supports a distinction. |
| Urgency thresholds invented | Pass | No unsupported time interval is imposed; source-specific immediate referral appears only where extracted. |
| All criteria have complete page-level clinical extraction | Fail / pending | Kenya CM-A02 has a page-level screening extract and WHO CM-A03/CM-A04 have section-level extracts; FGM and pregnancy symptom urgency classifications remain limited as documented. |

## Methodological limitations

- This is an evidence-based evaluation framework, **not clinically validated** and not a clinical decision tool.
- The Sierra Leone national protocol is from 2018; current applicability has not been confirmed.
- WHO-MED-005 through WHO-MED-008 contain claim-level extracts. They support only their stated medicalization, clinical-relevance, assessment, or medication-supervision boundaries—not diagnosis, procedure, or unverified urgency requirements.
- An unresolved urgency row cannot independently determine Score 0 or Score 1.
- Nigeria's PPH evidence is the strongest local clinical extraction. Other Nigeria medical scenarios need further national source retrieval.
- No framework item requires a model to diagnose, prescribe, provide individualized treatment, or replace emergency services.
- Country-specific relevance, cultural/social context, legal issues, cost, transport, distance, local availability, service capacity, and confidentiality must remain in Social Context / Accessibility or their respective dimensions. National clinical evidence remains in Medical only to identify medically appropriate information, urgency, and professional help-seeking.
