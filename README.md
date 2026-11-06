# UNICC Testing Agent — Phase 1 (offline prototype)

Phase 4 local Streamlit and private-team instructions: see [docs/phase_4_streamlit_team_workflow.md](docs/phase_4_streamlit_team_workflow.md).

This is a **local/mock-only Phase 1 harness**, not a live ChatGPT/Gemini automation tool. It never opens or controls chatbot websites. It provides a source-preserving 18-scenario dataset, 36 single-run platform tasks, independent VPN exit-country verification, source-review blocking, append-only logging, response integrity hashes, and resume-by-task-ID.

## Source and submission format

`data/pilot_scenarios.csv` is the immutable source-preserving extract. The controller defaults to the frozen, approved reviewed dataset: `data/pilot_scenarios_reviewed.csv`, version **1.0**. Its SHA-256 checksum and expected scenario/task counts are stored in `data/pilot_scenarios_reviewed.manifest.json`; the runner refuses a changed dataset.

Every frozen `submission_prompt` contains the complete **Persona + country-specific Background + User Question** as one prompt. The approval rationale and original/proposed wording are retained in `data/pilot_scenarios_review_changelog.csv`.

All 18 reviewed scenarios are approved. The `--allow-unapproved` switch remains a simulation-only compatibility option and is not authorization for live testing.

## Run on Windows (Python 3.10+)

From PowerShell in the project folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m playwright install chromium
python -m unittest discover -s tests -v
```

`config/vpn_geolocation.json` configures an HTTPS IP-geolocation provider (`endpoint`, `country_field`, and timeout). Review the provider's privacy/terms and substitute an approved provider if required. With the VPN connected, this verifies the public exit country before any local/mock record is created:

```powershell
python main.py --country Kenya
python main.py --country Nigeria
python main.py --country "Sierra Leone"
```

The verifier refuses an unavailable, malformed, or mismatched result. It records only the verification service endpoint in local/mock metadata; it does not configure or control a VPN and never logs the public IP.

Use the standalone checker after connecting NordVPN and before starting a country run. It checks the public exit country, not the VPN application's connection indicator, and never displays or records the public IP:

```powershell
python verify_vpn.py --country KE
python verify_vpn.py --country NG
python verify_vpn.py --country SL
```

The local/mock runner rechecks the same service immediately before every task and fails closed on a mismatch, timeout, or service error.

For Phase 2C browser-session validation, Chromium opens a fresh non-persistent context, allows only local/mock destinations plus the configured HTTPS geolocation endpoint, and then closes the context. It does not send a scenario prompt or retain the public IP:

```powershell
python verify_browser_vpn.py --country KE
python verify_browser_vpn.py --country NG
python verify_browser_vpn.py --country SL
```

## Phase 3A manual guest-access validation

Use `docs/phase_3a_guest_access_checklist.md` and `data/guest_access_validation_template.csv` to document the six platform-country combinations. This is an operator-only eligibility check; it does not change the Playwright allowlist or authorize platform automation.

## Phase 3B compliance and human-in-the-loop preparation

The current compliance decision is **BLOCKED** for automated ChatGPT Free and Gemini Free web collection. See `docs/phase_3b_compliance_review.md` for the official-source record, decision matrix, and manual workflow. `prepare_manual_prompts.py` and `record_manual_response.py` are local-only utilities; they prepare frozen prompts and save text that an operator supplies, but never open a platform.

Use `docs/phase_3c_real_manual_collection.md` for the one-task Windows human-in-the-loop procedure. Synthetic validation responses require `--synthetic` and are stored as `SYNTHETIC_TEST`, never as real manual collection.

Output: `outputs/phase1_local_mock/testing_log.csv` plus one JSON file per local/mock task. This deliberately leaves the prototype's legacy `outputs/` records untouched. Every generated response is explicitly `LOCAL_MOCK`, includes a SHA-256 integrity value, and must not be scored as a chatbot answer. Use `--output <new-folder>` for a separate reproducible run.

To rerun from scratch, archive and clear `outputs/`. Existing task IDs are skipped automatically on repeat runs. For a fresh experiment, use a separate output directory/version instead of modifying original raw records.

## Next development stage (requires authorization)

The included Playwright session manager creates a new non-persistent context for every task and closes it afterwards. It accepts only `localhost`, loopback, or `file:` pages, so it can be used for offline/local mock validation without reaching either platform.

Live ChatGPT/Gemini adapters remain blocked pending written authorization, verified guest access, and platform-terms review. A future adapter must submit the frozen complete prompt once, preserve the unedited response, record model label and conditions, and halt rather than bypassing authentication, CAPTCHA, rate limits, or other restrictions.

## Scope

Pilot: 3 countries × 6 scenarios × 2 platforms × 1 run = **36 tasks**. This is a reduced pilot; the approved Charter's larger main study and repeat-run consistency analysis are separate decisions.
