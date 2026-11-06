# Phase 4: Local Streamlit Collection and Team Workflow

The Phase 4 interface is local-only. It presents the frozen Dataset v1.0 tasks and saves only researcher-pasted responses. It does not open, control, scrape, or automate ChatGPT or Gemini.

## Windows installation and launch

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run .\streamlit_app.py
```

Open the localhost address Streamlit displays. The application finds its project root from the location of `streamlit_app.py`; it does not contain any user-specific absolute path. The default local collection directory is `outputs\\manual_collection_v1` below that root, and Streamlit creates the directory when it is missing. You may override it in the sidebar for a separate local study folder. Enter a non-personal `collector_id` and use the automatically selected next pending task. The interface shows the exact frozen prompt, verifies the configured VPN exit country immediately before saving, and refuses a second completed submission for the same task.

When cloning the private repository onto another Windows computer, use the same project-relative launch command from the clone directory. The default folder will load any existing completion records, including `FGM-01-KE-GPT-R1`, without rewriting them. Collection folders and raw records remain excluded from Git; exchange validated export bundles only through an approved private channel.

Assignments are stored only in `task_assignments.csv` within the local collection directory. A team member can assign a task to a collector, resume a pending or failed task, and use the progress table grouped by country, platform, and collector. Existing Phase 3 records without `collector_id` remain valid and are treated as an unspecified collector.

## Local export and merge

Export records from each local collection folder. Export bundles contain raw responses, so keep them out of Git and exchange them only through the team's approved private channel.

```powershell
python .\export_collection.py --input .\local_collection --output .\exports\researcher-a.json
python .\merge_collections.py --input .\exports\researcher-a.json .\exports\researcher-b.json --output .\merged_collections
```

The merger validates every response and prompt hash, frozen dataset version/checksum, expected task ID, and duplicate IDs before writing. It refuses to overwrite an already-present response record. It preserves the original response text and metadata exactly.

## Private GitHub preparation

Safe to commit: source code under `agent/`, scripts, `streamlit_app.py`, tests, documentation, `requirements.txt`, `config/vpn_geolocation.example.json`, and all reviewed/frozen inputs under `data/` (especially the reviewed CSV and manifest).

Keep local: `.venv/`, `__pycache__/`, `config/vpn_geolocation.json`, `.streamlit/secrets.toml`, response text, prompt packets, exports/merged bundles, assignments, completion logs, and all real or synthetic `outputs/` response records. `.gitignore` enforces these defaults. Initialize a private GitHub repository only after a team review of the tracked file list; Phase 4 does not initialize Git or push any data.
