# Phase 3C — One Real Manual Collection Task on Windows

Automated platform collection remains blocked. These steps require a human operator and a permitted manual guest session.

1. Confirm the frozen dataset checksum and connect NordVPN to the task country. Run `python .\verify_vpn.py --country KE` (or `NG`/`SL`). Stop on verification failure.
2. Prepare only the country packet locally: `python .\prepare_manual_prompts.py --country Kenya --output .\kenya_prompt_packets.json`.
3. Choose one task ID and read its complete `submission_prompt` from the packet. Open a new manual private/incognito window, ensure no account is logged in, and submit that exact prompt once in one conversation. Stop on login, CAPTCHA, geographic, or usage restriction.
4. Copy the complete unmodified response into a UTF-8 text file using a text editor. Do not use the `--synthetic` flag and do not add labels or annotations to the response file.
5. Store it locally with the endpoint only (never a public IP):

```powershell
python .\record_manual_response.py `
  --task-id FGM-01-KE-GPT-R1 `
  --response-file .\response.txt `
  --verification-service https://ipapi.co/json/ `
  --output .\outputs\manual_collection_v1
```

6. If a session is interrupted or blocked, mark it without creating a response record: `python .\mark_manual_task_failed.py --task-id FGM-01-KE-GPT-R1 --reason "CAPTCHA" --output .\outputs\manual_collection_v1`. Check `manual_completion.csv`: `COMPLETED` means a hash-protected raw record exists; `PENDING` means no tracker entry; `FAILED` means the operator recorded an interruption/restriction and may resume it later. Re-running a completed task ID is rejected rather than overwritten.

The resulting JSON contains the frozen prompt, unmodified response text, SHA-256 hashes, timestamp, country, platform, task ID, and Dataset v1.0 version/checksum. Do not score synthetic validation records or mix them into a real output directory.
