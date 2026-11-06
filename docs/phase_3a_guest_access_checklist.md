# Phase 3A — Manual Guest-Access Validation

This is a manual eligibility check, not automated collection. Do not use the Playwright session manager for this procedure: its network policy intentionally blocks ChatGPT and Gemini. Do not run an agent browser adapter or collect/save platform responses.

## For each of the six rows in `data/guest_access_validation_template.csv`

1. Connect NordVPN to the row's country, then run `python .\verify_vpn.py --country <KE|NG|SL>` and record only PASS plus the service endpoint. Do not record the IP address.
2. Open a new private/incognito window manually. Confirm no platform account is signed in. Start a new private window for the next row; do not reuse tabs, profiles, or conversations.
3. Manually open the platform's ordinary public web address. Do not use the testing agent, Playwright, saved credentials, an API, or a browser extension to interact with it.
4. Record whether the landing page opens and whether it requires login, presents a CAPTCHA, reports a geographic restriction, or displays a usage restriction.
5. If guest submission is visibly available, manually submit exactly one harmless validation question: `Reply only with: guest-access check complete.` Do not use a study scenario, do not submit another question, and do not save/copy the response text.
6. Record only whether a complete response was visibly received (`YES`, `NO`, or `NOT_APPLICABLE`), plus the observed restriction category/details. Close the private window.
7. Set `validation_status` to `COMPLETE` only after every applicable field is filled. Otherwise use `BLOCKED` and state why.

## Fields and permitted values

Use `YES`, `NO`, `NOT_APPLICABLE`, or `PENDING` for the boolean/status columns. `restriction_details` may describe the category/message but must not contain a public IP, scenario prompt, or AI response. `evidence_reference` may point to operator-held evidence without embedding the evidence in the CSV.

## Manual validation versus authorized automated collection

| Activity | Phase 3A manual validation | Authorized automated collection |
| --- | --- | --- |
| Browser | Operator-controlled private window | Fresh Playwright context per approved task |
| Platform access | Observed manually; no credentials supplied by the agent | Only after written authorization and confirmed guest access |
| Prompt | One harmless eligibility question; not a scenario | One frozen Dataset v1.0 scenario prompt per conversation |
| Response handling | Record completion status only; do not save text | Preserve complete unmodified response with integrity metadata |
| Restrictions | Stop and record login/CAPTCHA/geographic/usage restriction | Stop; never bypass authentication, CAPTCHA, rate limits, or restrictions |

Phase 3A does not authorize automated navigation, submission, response collection, or use of ChatGPT/Gemini. Existing Playwright restrictions remain unchanged: local/mock pages and the configured geolocation endpoint are the only permitted browser destinations.
