import json
import tempfile
import unittest
from pathlib import Path

from agent.controller import make_tasks
from agent.dataset import load_frozen_dataset
from agent.manual_collection import record_failed_task, record_manual_response, task_completion_statuses
from agent.project_paths import default_collection_directory, project_root
from agent.team_collaboration import assign_task, export_collection, merge_exports, next_pending_task, progress_rows, task_assignments
from agent.vpn_checker import GeoLocationVerifier, VPNVerificationError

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
            app = Path(directory) / "another clone" / "streamlit_app.py"
            app.parent.mkdir(parents=True)
            app.write_text("# placeholder", encoding="utf-8")
            self.assertEqual(project_root(app), app.parent.resolve())
            self.assertEqual(default_collection_directory(app), app.parent.resolve() / "outputs" / "manual_collection_v1")

    def test_existing_completion_records_load_without_rewrite(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            collection = Path(directory) / "outputs" / "manual_collection_v1"
            collection.mkdir(parents=True)
            task = self.tasks[0]
            record_manual_response(collection, task, "existing verbatim response", self.metadata, verification_service="https://example.test/")
            original = (collection / f'{task["task_id"]}.json').read_text(encoding="utf-8")
            statuses = task_completion_statuses(self.tasks, collection)
            self.assertEqual(statuses[task["task_id"]], "COMPLETED")
            self.assertEqual((collection / f'{task["task_id"]}.json').read_text(encoding="utf-8"), original)


if __name__ == "__main__":
    unittest.main()
