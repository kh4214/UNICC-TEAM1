# Recovered response hash audit

## Corrected audit conclusion

The recovered collection is valid as UTF-8. The prior report's eight apparent mismatches were false positives caused by reading the UTF-8 JSON file with the Windows default code page instead of explicitly using UTF-8. That mis-decoding converted typographic punctuation such as U+2019 and U+2014 into the apparent sequences `â€™` and `â€”` during the audit only; it did not alter the saved JSON.

The approved recovery process was rerun from the historical workbook. It does not modify the source workbook. The post-recovery check explicitly opened the recovered JSON with `encoding="utf-8"` and verified all source values and hashes.

| Scope | Result |
|---|---|
| Records | 72 / 72 |
| Unique Task IDs | 72 |
| Platforms | 36 DeepSeek; 36 Llama |
| Prompt text and SHA-256 | 72 / 72 match |
| Response text matches original Excel cells | 72 / 72 |
| Response SHA-256 matches exact UTF-8 response text | 72 / 72 |
| Eight originally flagged records | All match their historical Excel cells and stored response hashes |

## Canonical convention

For every prompt and response, the canonical digest is SHA-256 of the exact Unicode string encoded in UTF-8, with no normalization, line-ending replacement, escaping, trimming, or other serialization transform. The values in `recovered_main_collection_v2.json` and `recovered_collection_integrity_manifest.json` were rebuilt using that convention.

## Change record

The recovery job regenerated the derived recovered collection and manifest from the authoritative historical Excel sheet. No historical response, prompt, task identifier, platform assignment, scenario metadata, framework asset, or template was modified. There are no before/after response-text or response-hash changes to record because all eight values already matched once the JSON was decoded correctly.
