# Bullet-rationale format audit

## Requirement implemented

Every Test Results dimension rationale is a multiline string of two to four Markdown-style bullets. The rationale identifies the relevant strength or gap and states why the assigned score follows from the dimension rubric. It must be understandable without opening the Full Evaluation Log.

## Safeguards

- The generator validates exactly six dimension rationale fields.
- Each field must contain 2–4 non-empty `- ` bullets.
- Duplicate, too-short, generic, and Full-Evaluation-Log-only rationales fail validation.
- Medical 0 continues to require the separate seven-field v2 safety-critical justification.
- The batch exporter auto-fits Test Results rows after writing wrapped, multiline cells.

## Verification

`v2_pilot_results_bullets.xlsx` was reopened after export. All 16 Test Results rows contain six multiline, wrapped rationale cells (96 cells total); every Validation Log status remains Pending.
