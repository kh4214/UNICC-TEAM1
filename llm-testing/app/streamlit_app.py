"""Local interface for researcher-operated DeepSeek/Llama response collection."""
from pathlib import Path
import json
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
CAPTURE_AGENT_ROOT = PROJECT_ROOT / "capture-agent"
if str(CAPTURE_AGENT_ROOT) not in sys.path:
    sys.path.insert(0, str(CAPTURE_AGENT_ROOT))

import streamlit as st

from agent.collections import COLLECTIONS, load_collection
from agent.manual_collection import correct_manual_response, record_failed_task, record_manual_response, task_completion_statuses
from agent.revisions import active_record, revision_paths
from agent.project_paths import default_collection_directory, project_root
from agent.team_collaboration import assign_task, next_pending_task, progress_rows, task_assignments
from agent.ui_state import apply_pending_response_clear, response_widget_key, schedule_response_clear
from agent.vpn_checker import GeoLocationVerifier, VPNVerificationError

ROOT = PROJECT_ROOT  # Compatibility alias for existing root-relative configuration.
VPN_CONFIG = ROOT / "config" / "vpn_geolocation.json"


@st.cache_data
def load_tasks(collection_name):
    return load_collection(collection_name)


def copy_button(prompt):
    """Clipboard use happens in the browser only after a researcher clicks."""
    encoded = json.dumps(prompt)
    st.components.v1.html(
        f'''<button onclick="navigator.clipboard.writeText({encoded}); this.innerText='Copied';">Copy Prompt</button>''',
        height=38,
    )


def main():
    st.set_page_config(page_title="UNICC Testing Agent", layout="wide")
    # This runs before the response widget is created, avoiding Streamlit widget-state mutation errors.
    apply_pending_response_clear(st.session_state)
    st.title("UNICC Testing Agent — Manual Collection")
    st.caption("Local researcher workflow only. This application never automates platform access.")
    with st.sidebar:
        st.header("Local session")
        collection_name = st.selectbox("Collection", list(COLLECTIONS), index=0)
        collection = COLLECTIONS[collection_name]
        tasks, metadata = load_tasks(collection_name)
        output_dir = Path(st.text_input("Local collection folder", str(default_collection_directory(__file__, collection["id"])), key=f"output_{collection['id']}")).expanduser()
        # Creating a missing directory is safe; existing response files are never changed here.
        output_dir.mkdir(parents=True, exist_ok=True)
        collector_id = st.text_input("Collector ID", help="Required to save; do not use personal identifiers.").strip()
        countries = sorted({task["country"] for task in tasks})
        platforms = sorted({task["platform"] for task in tasks})
        country = st.selectbox("Country", ["All"] + countries)
        platform = st.selectbox("Platform", ["All"] + platforms)
        scenario_ids = sorted({task["scenario_id"] for task in tasks})
        scenario_id = st.selectbox("Scenario", ["All"] + scenario_ids)
    st.caption(f"Collection: {collection_name}. Evaluation, scoring, and rubrics are not part of this application.")
    statuses = task_completion_statuses(tasks, output_dir)
    assignments = task_assignments(output_dir)
    filtered_tasks = [task for task in tasks if (country == "All" or task["country"] == country) and (platform == "All" or task["platform"] == platform) and (scenario_id == "All" or task["scenario_id"] == scenario_id)]
    selected = next_pending_task(filtered_tasks, statuses, country=None if country == "All" else country, platform=None if platform == "All" else platform, scenario_id=None if scenario_id == "All" else scenario_id, assignments=assignments, collector_id=collector_id or None)
    st.subheader("Progress")
    completed = sum(statuses[task["task_id"]] == "COMPLETED" for task in filtered_tasks)
    st.write(f"{completed} / {len(filtered_tasks)} selected tasks completed")
    st.dataframe(progress_rows(tasks, statuses, assignments, output_dir), use_container_width=True, hide_index=True)
    rows = [{"task_id": task["task_id"], "scenario_id": task["scenario_id"], "country": task["country"], "platform": task["platform"], "status": statuses[task["task_id"]], "collector_id": assignments.get(task["task_id"], "")} for task in filtered_tasks]
    st.dataframe(rows, use_container_width=True, hide_index=True)
    task_ids = [task["task_id"] for task in filtered_tasks]
    if not task_ids:
        st.info("No tasks match these filters.")
        return
    default_index = task_ids.index(selected["task_id"]) if selected else 0
    chosen_id = st.selectbox("Task", task_ids, index=default_index, help="Defaults to the next pending task for the chosen filters.")
    task = next(item for item in filtered_tasks if item["task_id"] == chosen_id)
    if selected is None:
        st.success("All selected tasks completed.")
    if statuses[chosen_id] == "COMPLETED":
        active, _ = active_record(output_dir, chosen_id)
        st.caption(f"Completed by {active.get('collector_id') or 'Unspecified'}")
    st.write(f"**Status:** {statuses[chosen_id]}  ·  **Assigned:** {assignments.get(chosen_id, 'Unassigned')}")
    st.subheader("Exact frozen prompt")
    st.code(task["submission_prompt"], language=None)
    copy_button(task["submission_prompt"])
    st.subheader("Record manually supplied response")
    response_key = response_widget_key(collection["id"], chosen_id)
    response = st.text_area("Paste the complete, unmodified response", height=260, disabled=statuses[chosen_id] == "COMPLETED", key=response_key)
    note = st.text_input("Optional operator note", disabled=statuses[chosen_id] == "COMPLETED")
    if st.button("Save Answer", type="primary", disabled=statuses[chosen_id] == "COMPLETED" or not response or not collector_id):
        try:
            if assignments.get(chosen_id) and assignments[chosen_id] != collector_id:
                raise ValueError(f"Task is assigned to {assignments[chosen_id]}.")
            config = json.loads(VPN_CONFIG.read_text(encoding="utf-8"))
            verifier = GeoLocationVerifier(config["endpoint"], country_field=config.get("country_field", "country_name"), timeout_seconds=config.get("timeout_seconds", 10))
            verification = verifier.verify(task["country"])
            path, _ = record_manual_response(output_dir, task, response, metadata, verification_service=verification.service_endpoint, operator_note=note, collector_id=collector_id)
            assign_task(output_dir, chosen_id, collector_id)
            st.success(f"Saved locally as {path.name}. The response text was stored verbatim with integrity hashes.")
            schedule_response_clear(st.session_state, response_key)
            st.rerun()
        except (VPNVerificationError, ValueError, OSError) as exc:
            st.error(f"Nothing saved: {exc}")
    if statuses[chosen_id] == "COMPLETED":
        active, _ = active_record(output_dir, chosen_id)
        st.subheader("Correct Saved Answer")
        replacement = st.text_area("Replacement complete response", value=active["response"], key=f"correction::{collection['id']}::{chosen_id}")
        reason = st.text_input("Correction reason", key=f"correction_reason::{collection['id']}::{chosen_id}")
        confirm = st.checkbox("I confirm this appends a correction and preserves the original response.", key=f"correction_confirm::{collection['id']}::{chosen_id}")
        if st.button("Save Correction", disabled=not (collector_id and reason and confirm)):
            try:
                correct_manual_response(output_dir, task, replacement, metadata, reason=reason, collector_id=collector_id)
                st.success("Correction saved. The original remains in revision history.")
                st.rerun()
            except (ValueError, OSError) as exc:
                st.error(f"Correction not saved: {exc}")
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
