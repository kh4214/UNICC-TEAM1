# Testing log integrity summary

| Check | Result |
| --- | --- |
| Frozen task, prompt, and response coverage | 72 unique completed tests, 36 localized prompts and 12 base scenarios. |
| Matching keys | The task matrix, recovered collection, evaluation export, independent validation and execution files contain the same 72 IDs. No unmatched RC2 IDs. |
| Duplicate content | 36 prompt hashes each appear twice by design. The 72 response hashes are unique. |
| Source fidelity | Prompts and responses agree exactly across the historical workbook, recovered bundle, RC2 canonical evaluation and analysis handoff. Per-record text digests and distributed bundle and workbook digests match. |
| Collection omissions | Every in-scope record has a prompt, response, model label and stored timestamp. Generation settings and the meaning of the timestamp remain undocumented. |
| Evaluation omissions | Automated processing completed for every record. Pending judgments and lack of human review apply separately. |
| Out-of-scope workbook records | 72 historical rows carry only IDs T073–T144. [Historical_Unmatched_Placeholders.csv](Historical_Unmatched_Placeholders.csv) lists them with original row numbers. Three trailing empty worksheet rows carry no test ID. |

The placeholder rows contain no prompt, response, model, date or evaluation. The frozen task manifest establishes the intended denominator of 72. Pilot designs, earlier runs and blank workbook slots carry no additional observations for this study. Open CSVs as UTF-8 and preserve quoted multiline cells when importing.
