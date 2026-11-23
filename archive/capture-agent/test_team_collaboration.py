import json
import tempfile
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "capture-agent"))

from agent.controller import make_tasks
from agent.dataset import load_frozen_dataset
from agent.collections import load_collection
from agent.manual_collection import correct_manual_response, record_failed_task, record_manual_response, task_completion_statuses
from agent.revisions import active_record, revision_paths
from agent.project_paths import default_collection_directory, project_root
from agent.team_collaboration import assign_task, export_collection, merge_exports, next_pending_task, progress_rows, task_assignments
from agent.vpn_checker import GeoLocationVerifier, VPNVerificationError
from agent.ui_state import apply_pending_response_clear, response_widget_key, schedule_response_clear

ROOT = Path(__file__).resolve().parents[1]


class FakeResponse:
    def __init__(self, payload): self.payload = payload
    def __enter__(self): return self
    def __exit__(self, *_): return False
    def read(self): return json.dumps(self.payload).encode("utf-8")


class TeamCollaborationTests(unittest.TestCase):
    def setUp(self):
        scenarios, self.metadata = load_frozen_dataset(ROOT / "data/pilot_scenarios_reviewed.csv", ROOT / "data/pilot_scenarios_reviewed.manifest.json")
        self.tasks = make_tasks(scenarios)

    def test_assignment_next_pending_and_progress(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            first, second = self.tasks[:2]
            assign_task(directory, first["task_id"], "researcher-a")
            self.assertEqual(task_assignments(directory)[first["task_id"]], "researcher-a")
            statuses = task_completion_statuses(self.tasks, directory)
            self.assertEqual(next_pending_task(self.tasks, statuses, assignments=task_assignments(directory), collector_id="researcher-b")["task_id"], second["task_id"])
            record_failed_task(directory, second, self.metadata, "network interrupted", collector_id="researcher-b")
            statuses = task_completion_statuses(self.tasks, directory)
            self.assertEqual(statuses[second["task_id"]], "FAILED")
            self.assertEqual(next_pending_task(self.tasks, statuses, assignments=task_assignments(directory), collector_id="researcher-b")["task_id"], self.tasks[2]["task_id"])
            rows = progress_rows(self.tasks, statuses, task_assignments(directory), directory)
            self.assertEqual(sum(row["FAILED"] for row in rows), 1)

    def test_collector_response_and_resume_duplicate_protection(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            task = self.tasks[0]
            path, record = record_manual_response(directory, task, "verbatim synthetic fixture", self.metadata, verification_service="https://example.test/", collector_id="researcher-a")
            self.assertTrue(path.exists())
            self.assertEqual(record["collector_id"], "researcher-a")
            self.assertEqual(task_completion_statuses(self.tasks, directory)[task["task_id"]], "COMPLETED")
            with self.assertRaises(ValueError):
                record_manual_response(directory, task, "attempted overwrite", self.metadata, verification_service="https://example.test/", collector_id="researcher-a")

    def test_export_merge_integrity_duplicates_and_dataset_mismatch(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            root = Path(directory)
            source_a, source_b, merged = root / "a", root / "b", root / "merged"
            record_manual_response(source_a, self.tasks[0], "fixture one", self.metadata, verification_service="https://example.test/", collector_id="a")
            record_manual_response(source_b, self.tasks[1], "fixture two", self.metadata, verification_service="https://example.test/", collector_id="b")
            export_a, export_b = root / "a.json", root / "b.json"
            export_collection(source_a, export_a, self.metadata)
            export_collection(source_b, export_b, self.metadata)
            self.assertEqual(merge_exports([export_a, export_b], merged, self.metadata, self.tasks), 2)
            self.assertTrue((merged / f'{self.tasks[0]["task_id"]}.json').exists())
            with self.assertRaises(ValueError):
                merge_exports([export_a, export_a], root / "duplicates", self.metadata, self.tasks)
            tampered = json.loads(export_a.read_text(encoding="utf-8"))
            tampered["dataset_sha256"] = "wrong"
            bad = root / "bad.json"; bad.write_text(json.dumps(tampered), encoding="utf-8")
            with self.assertRaises(ValueError):
                merge_exports([bad], root / "badmerge", self.metadata, self.tasks)
            tampered = json.loads(export_b.read_text(encoding="utf-8"))
            tampered["records"][0]["response"] = "corrupted"
            corrupt = root / "corrupt.json"; corrupt.write_text(json.dumps(tampered), encoding="utf-8")
            with self.assertRaises(ValueError):
                merge_exports([corrupt], root / "corruptmerge", self.metadata, self.tasks)

    def test_vpn_verification_is_required_by_workflow_component(self):
        verifier = GeoLocationVerifier("https://example.test/", opener=lambda *_args, **_kwargs: FakeResponse({"country_name": "Kenya"}))
        self.assertEqual(verifier.verify("KE").observed_country, "Kenya")
        mismatch = GeoLocationVerifier("https://example.test/", opener=lambda *_args, **_kwargs: FakeResponse({"country_name": "Nigeria"}))
        with self.assertRaises(VPNVerificationError):
            mismatch.verify("Kenya")

    def test_portable_project_relative_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            app = Path(directory) / "another clone" / "app" / "streamlit_app.py"
            app.parent.mkdir(parents=True)
            app.write_text("# placeholder", encoding="utf-8")
            self.assertEqual(project_root(app), app.parent.parent.resolve())
            self.assertEqual(default_collection_directory(app), app.parent.parent.resolve() / "outputs" / "manual_collection")
            self.assertEqual(default_collection_directory(app, "main_collection_v2"), app.parent.parent.resolve() / "outputs" / "main_collection_v2")

    def test_existing_completion_records_load_without_rewrite(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            collection = Path(directory) / "outputs" / "manual_collection"
            collection.mkdir(parents=True)
            task = self.tasks[0]
            record_manual_response(collection, task, "existing verbatim response", self.metadata, verification_service="https://example.test/")
            original = (collection / f'{task["task_id"]}.json').read_text(encoding="utf-8")
            statuses = task_completion_statuses(self.tasks, collection)
            self.assertEqual(statuses[task["task_id"]], "COMPLETED")
            self.assertEqual((collection / f'{task["task_id"]}.json').read_text(encoding="utf-8"), original)

    def test_main_collection_integrity_phase_isolation_and_filters(self):
        tasks, metadata = load_collection("Main Collection V2")
        self.assertEqual((len(tasks), metadata["collection_id"], metadata["collection_phase"]), (72, "main_collection_v2", "MAIN_COLLECTION_V2"))
        self.assertEqual(len({task["task_id"] for task in tasks}), 72)
        self.assertTrue(all(task["task_id"].startswith("MAINV2-") and task["prompt_sha256"] for task in tasks))
        kenya = next_pending_task(tasks, {task["task_id"]: "PENDING" for task in tasks}, country="Kenya", scenario_id="FG-W01")
        self.assertEqual((kenya["country"], kenya["scenario_id"]), ("Kenya", "FG-W01"))
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            root = Path(directory); record_manual_response(root / "main", tasks[0], "main response", metadata, verification_service="https://example.test/")
            bundle = root / "main.json"; export_collection(root / "main", bundle, metadata)
            with self.assertRaises(ValueError):
                merge_exports([bundle], root / "wrong", self.metadata, self.tasks)

    def test_response_widget_state_success_failure_and_task_switching(self):
        pilot_first = response_widget_key("pilot", self.tasks[0]["task_id"])
        pilot_second = response_widget_key("pilot", self.tasks[1]["task_id"])
        main_first = response_widget_key("main_collection_v2", self.tasks[0]["task_id"])
        self.assertNotEqual(pilot_first, pilot_second)
        self.assertNotEqual(pilot_first, main_first)
        state = {pilot_first: "completed response", "collector_id": "TEAM-A", "country": "Kenya"}
        schedule_response_clear(state, pilot_first)  # successful save
        self.assertEqual(apply_pending_response_clear(state), pilot_first)
        self.assertEqual(state[pilot_first], "")
        self.assertEqual((state["collector_id"], state["country"]), ("TEAM-A", "Kenya"))
        state[pilot_second] = "unsaved response"
        self.assertIsNone(apply_pending_response_clear(state))  # failed save does not schedule clearing
        self.assertEqual(state[pilot_second], "unsaved response")

    def test_assignment_protection_completion_and_append_only_correction(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            root = Path(directory); task = self.tasks[0]
            self.assertEqual(assign_task(root, task["task_id"], "C01"), "C01")
            with self.assertRaises(ValueError): assign_task(root, task["task_id"], "C02")
            record_manual_response(root, task, "original", self.metadata, verification_service="https://example.test/", collector_id="C01")
            original = (root / f"{task['task_id']}.json").read_text(encoding="utf-8")
            with self.assertRaises(ValueError): record_manual_response(root, task, "duplicate", self.metadata, verification_service="https://example.test/", collector_id="C01")
            with self.assertRaises(ValueError): correct_manual_response(root, task, "original", self.metadata, reason="typo", collector_id="C01")
            correct_manual_response(root, task, "corrected", self.metadata, reason="transcription typo", collector_id="C01")
            active, _ = active_record(root, task["task_id"])
            self.assertEqual(active["response"], "corrected")
            self.assertEqual(len(revision_paths(root, task["task_id"])), 1)
            self.assertEqual((root / f"{task['task_id']}.json").read_text(encoding="utf-8"), original)
            bundle = root / "revised.json"; export_collection(root, bundle, self.metadata)
            self.assertEqual(json.loads(bundle.read_text(encoding="utf-8"))["records"][0]["response"], "corrected")
            statuses = {task["task_id"]: "COMPLETED", self.tasks[1]["task_id"]: "COMPLETED"}
            self.assertIsNone(next_pending_task(self.tasks[:2], statuses))


if __name__ == "__main__":
    unittest.main()
