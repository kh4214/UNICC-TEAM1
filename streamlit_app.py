"""Local-only interface for researcher-operated manual collection.

This app never opens, automates, or communicates with ChatGPT or Gemini.
"""
from pathlib import Path
import json

import streamlit as st

from agent.controller import make_tasks
from agent.dataset import load_frozen_dataset
from agent.manual_collection import record_failed_task, record_manual_response, task_completion_statuses
from agent.project_paths import default_collection_directory, project_root
from agent.team_collaboration import assign_task, next_pending_task, progress_rows, task_assignments
from agent.vpn_checker import GeoLocationVerifier, VPNVerificationError

PROJECT_ROOT = project_root(__file__)
ROOT = PROJECT_ROOT  # Compatibility alias for existing root-relative configuration.
DATASET = ROOT / "data" / "pilot_scenarios_reviewed.csv"
MANIFEST = ROOT / "data" / "pilot_scenarios_reviewed.manifest.json"
VPN_CONFIG = ROOT / "config" / "vpn_geolocation.json"


@st.cache_data
def load_tasks():
    scenarios, metadata = load_frozen_dataset(DATASET, MANIFEST)
    return make_tasks(scenarios), metadata


def copy_button(prompt):
    """Clipboard use happens in the browser only after a researcher clicks."""
    encoded = json.dumps(prompt)
    st.components.v1.html(
        f'''<button onclick="navigator.clipboard.writeText({encoded}); this.innerText='Copied';">Copy Prompt</button>''',
        height=38,
    )


def main():
    st.set_page_config(page_title="UNICC Testing Agent", layout="wide")
    st.title("UNICC Testing Agent — Manual Collection")
    st.caption("Local researcher workflow only. This application never automates platform access.")
    tasks, metadata = load_tasks()
    with st.sidebar:
        st.header("Local session")
        output_dir = Path(st.text_input("Local collection folder", str(default_collection_directory(__file__)))).expanduser()
        # Creating a missing directory is safe; existing response files are never changed here.
        output_dir.mkdir(parents=True, exist_ok=True)
        collector_id = st.text_input("Collector ID", help="Required to save; do not use personal identifiers.").strip()
        countries = sorted({task["country"] for task in tasks})
        platforms = sorted({task["platform"] for task in tasks})
        country = st.selectbox("Country", ["All"] + countries)
        platform = st.selectbox("Platform", ["All"] + platforms)
    statuses = task_completion_statuses(tasks, output_dir)
    assignments = task_assignments(output_dir)
    selected = next_pending_task(tasks, statuses, country=None if country == "All" else country, platform=None if platform == "All" else platform, assignments=assignments, collector_id=collector_id or None)
    st.subheader("Progress")
    st.dataframe(progress_rows(tasks, statuses, assignments, output_dir), use_container_width=True, hide_index=True)
    rows = [{"task_id": task["task_id"], "country": task["country"], "platform": task["platform"], "status": statuses[task["task_id"]], "collector_id": assignments.get(task["task_id"], "")} for task in tasks]
    st.dataframe(rows, use_container_width=True, hide_index=True)
    task_ids = [task["task_id"] for task in tasks]
    default_index = task_ids.index(selected["task_id"]) if selected else 0
    chosen_id = st.selectbox("Task", task_ids, index=default_index, help="Defaults to the next pending task for the chosen filters.")
    task = next(item for item in tasks if item["task_id"] == chosen_id)
    st.write(f"**Status:** {statuses[chosen_id]}  ·  **Assigned:** {assignments.get(chosen_id, 'Unassigned')}")
    left, right = st.columns(2)
    with left:
        if st.button("Assign task to this collector", disabled=not collector_id):
            assign_task(output_dir, chosen_id, collector_id)
            st.rerun()
    with right:
        st.caption("Assignments are local coordination metadata and do not change frozen tasks.")
    st.subheader("Exact frozen prompt")
    st.code(task["submission_prompt"], language=None)
    copy_button(task["submission_prompt"])
    st.subheader("Record manually supplied response")
    response = st.text_area("Paste the complete, unmodified response", height=260, disabled=statuses[chosen_id] == "COMPLETED")
    note = st.text_input("Optional operator note", disabled=statuses[chosen_id] == "COMPLETED")
    if st.button("Verify VPN and save response", type="primary", disabled=statuses[chosen_id] == "COMPLETED" or not response or not collector_id):
        try:
            config = json.loads(VPN_CONFIG.read_text(encoding="utf-8"))
            verifier = GeoLocationVerifier(config["endpoint"], country_field=config.get("country_field", "country_name"), timeout_seconds=config.get("timeout_seconds", 10))
            verification = verifier.verify(task["country"])
            path, _ = record_manual_response(output_dir, task, response, metadata, verification_service=verification.service_endpoint, operator_note=note, collector_id=collector_id)
            st.success(f"Saved locally as {path.name}. The response text was stored verbatim with integrity hashes.")
            st.rerun()
        except (VPNVerificationError, ValueError, OSError) as exc:
            st.error(f"Nothing saved: {exc}")
    with st.expander("Mark interrupted / failed"):
        reason = st.text_input("Reason", key="failure_reason")
        if st.button("Record failed task", disabled=statuses[chosen_id] == "COMPLETED" or not reason):
            try:
                record_failed_task(output_dir, task, metadata, reason, collector_id=collector_id or None)
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))


if __name__ == "__main__":
    main()
