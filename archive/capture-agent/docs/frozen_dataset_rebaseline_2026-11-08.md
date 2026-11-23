# Frozen pilot dataset checksum re-baseline

Date: 2026-11-08

This is a checksum-baseline correction, not a revision to the research dataset.

- Dataset: `llm-testing/data/pilot_scenarios_reviewed.csv`
- Manifest: `llm-testing/data/pilot_scenarios_reviewed.manifest.json`
- Previous manifest SHA-256: `3a8c2eef121858135b22b7fe758b21e1d4de005b44d7491a31d2c0fca291890e`
- Approved canonical SHA-256: `72a00915602a26b38301fba271ba3fba37295a9618bff1a7bcc5d390b7336f57`

The project owner confirmed that the Git-committed CSV is the team-reviewed, approved Pilot Dataset and explicitly authorized re-baselining the manifest. The previous manifest checksum matched neither the Git LF blob nor the Windows CRLF checkout.

The repository now applies the path-specific policy `llm-testing/data/pilot_scenarios_reviewed.csv text eol=lf`. The validator continues to hash actual bytes strictly; the canonical approved LF bytes must match the manifest exactly on every platform.

Validation after the re-baseline must confirm the canonical hash, LF-only line endings, manifest match, rejection of modified data, and the full test suite.
