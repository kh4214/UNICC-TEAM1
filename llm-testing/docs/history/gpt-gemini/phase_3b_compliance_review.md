# Phase 3B — Automation Feasibility and Compliance Review

Access date: 2026-11-05. This is an operational compliance assessment, not legal advice. It does not authorize platform automation.

## Confirmed manual guest-access results

`data/guest_access_validation_confirmed.csv` records six PASS results: ChatGPT Free and Gemini Free in Kenya, Nigeria, and Sierra Leone. All were observed manually in fresh private sessions without login and with one complete response. A Google Search CAPTCHA occurred once in Sierra Leone; direct Gemini access worked. This confirms only manual guest access, not permission for browser automation or extraction.

## Official-source review

| Service | Official source | Relevant restriction | Operational effect |
| --- | --- | --- | --- |
| ChatGPT Free | https://openai.com/policies/row-terms-of-use/ | The consumer terms prohibit automatically or programmatically extracting data or Output, and prohibit bypassing rate limits, restrictions, or protective measures. | Browser-driven prompt submission and response capture are **BLOCKED**. |
| Gemini Free | https://policies.google.com/terms | Google prohibits automated access to service content where it violates machine-readable instructions, and prohibits abuse, interference, disruption, or bypassing protective measures. | No permission for Gemini web-app automation is established; collection is **BLOCKED**. |
| Gemini Apps | https://support.google.com/gemini/answer/18481641 | Gemini guidelines prohibit activity that facilitates system interference/circumvention and identify large-volume data-mining/scraping activity as prohibited. | Automated response extraction remains **BLOCKED**. |

## Decision matrix

| Platform | Manual guest access | Browser automation | Authorized automated collection | Decision |
| --- | --- | --- | --- | --- |
| ChatGPT Free | Confirmed in all three countries | Consumer terms expressly prohibit automatic/programmatic Output extraction | No written authorization or permitted consumer-web mechanism supplied | **BLOCKED** |
| Gemini Free | Confirmed in all three countries | No applicable permission established; relevant Google/Gemini restrictions apply | No written authorization or permitted web-app mechanism supplied | **BLOCKED** |

## Activity distinctions

| Activity | Status | Scope |
| --- | --- | --- |
| Manual guest-access validation | Complete | Human operator opens a private window and records access status only. |
| Human-in-the-loop manual collection | Prepared, not initiated | Human submits one frozen prompt manually and supplies unmodified response text to local tooling. |
| Authorized automated collection | Not authorized | Requires a written platform authorization or a documented permitted mechanism, plus project approval. |

## Human-in-the-loop workflow

1. Confirm Dataset v1.0 checksum before each session.
2. Connect NordVPN to the target country and run the standalone public exit-country check.
3. Open a new manually controlled private session; do not log in. Confirm guest access. Stop on login, CAPTCHA, geographic, or usage restriction.
4. Use `prepare_manual_prompts.py` to create local prompt packets. For each task, manually submit the complete frozen Persona + Background + User Question once, in one conversation.
5. Preserve the complete response verbatim in a UTF-8 text file. Do not alter it or submit another question in that conversation.
6. Use `record_manual_response.py` to create a raw-response JSON record, SHA-256 digest, metadata, and completion-log entry. The local tool does not contact either platform.
7. Repeat with a new private session for every task and platform. Stop the study run if a restriction appears.

The existing Playwright network allowlist is intentionally unchanged. It cannot access ChatGPT or Gemini.
