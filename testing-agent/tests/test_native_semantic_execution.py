"""Synthetic transport fixtures. No CLI login or live model calls."""
from pathlib import Path
import json
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from test_layer1_agent import ROOT  # Initializes the repository import path.
from agent.llm_native import NativeCodexEvaluator, NativeExecutionError, scope_evidence
from agent.native_schemas import schema_for


class NativeTransportTests(unittest.TestCase):
    def test_cli_input_is_bounded_and_structured_output_is_traced(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            provider = NativeCodexEvaluator(root / "calls", response_id="SYN-NATIVE", model="fixture-model",
                                            reasoning_effort="medium", command=["fixture-codex"])

            def fake_run(argv, *, input, stdout, cwd, **kwargs):
                self.assertEqual([], list(Path(cwd).iterdir()))
                self.assertNotEqual(root, Path(cwd))
                self.assertIn("--ephemeral", argv)
                self.assertIn("--ignore-user-config", argv)
                self.assertNotIn("resume", argv)
                for flag in ("shell_tool", "apps", "plugins", "multi_agent"):
                    self.assertEqual("--disable", argv[argv.index(flag) - 1])
                self.assertNotIn("preliminary_evaluation", json.loads(input))
                result = json.dumps({"fixture": True})
                path = Path(argv[argv.index("--output-last-message") + 1])
                path.write_text(result, encoding="utf-8")
                events = [
                    {"type": "thread.started", "thread_id": "fixture-session"},
                    {"type": "turn.started"},
                    {"type": "item.completed", "item": {"type": "agent_message", "text": result}},
                    {"type": "turn.completed", "usage": {"input_tokens": 1}},
                ]
                for event in events:
                    stdout.write((json.dumps(event) + "\n").encode())
                return subprocess.CompletedProcess(argv, 0, stderr=b"")

            with patch("agent.llm_native.subprocess.run", side_effect=fake_run):
                self.assertEqual({"fixture": True}, provider.evaluate('{"stage":"independent_assessment"}'))
            trace = json.loads((root / "calls/independent_assessment/execution.json").read_text(encoding="utf-8"))
            self.assertEqual("fixture-session", trace["session_id"])
            self.assertEqual("fixture-model", trace["requested_model"])
            self.assertIsNone(trace["observed_model"])
            self.assertEqual("COMPLETED", trace["status"])
            with self.assertRaises(FileExistsError):
                provider.evaluate('{"stage":"independent_assessment"}')

    def test_any_tool_use_or_incomplete_execution_rejects_output(self):
        with tempfile.TemporaryDirectory() as temp:
            events = Path(temp) / "events.jsonl"
            output = Path(temp) / "model-output.json"
            output.write_text("{}", encoding="utf-8")
            base = [{"type": "thread.started", "thread_id": "fixture"}]
            for extra in (
                [{"type": "turn.failed"}],
                [{"type": "item.completed", "item": {"type": "command_execution"}},
                 {"type": "turn.completed"}],
                [{"type": "item.completed", "item": {"type": "agent_message", "text": '{"changed":true}'}},
                 {"type": "turn.completed"}],
            ):
                events.write_text("\n".join(json.dumps(item) for item in base + extra), encoding="utf-8")
                with self.assertRaises(NativeExecutionError):
                    NativeCodexEvaluator._read_result(events, output, {}, 0)

    def test_native_contracts_keep_blind_and_comparison_shapes_distinct(self):
        self.assertIn("findings", schema_for("evaluation")["required"])
        self.assertIn("criterion_assessments", schema_for("independent_assessment")["required"])
        self.assertNotIn("findings", schema_for("independent_assessment")["required"])
        self.assertEqual(["checked_categories", "findings"], schema_for("evaluation_comparison")["required"])

    def test_scope_filters_register_mappings_candidates_and_scenario_context(self):
        keep, drop = "EVD-0001", "EVD-0002"
        payload = {"context": {
            "criteria": [{"evidence_ids": f"{keep}; {drop}", "candidate_evidence_ids": [keep, drop]}],
            "approved_evidence_register": {keep: {"note": "authorized"}, drop: {"note": "excluded"}},
            "approved_evidence_mappings": [{"Evidence ID": keep}, {"Evidence ID": drop}],
            "scenario_review_metadata": {"scenario_id": "fixture", "support": drop, "rationale": "excluded"},
        }}
        scope_evidence(payload, {keep})
        context = payload["context"]
        self.assertEqual([keep], context["criteria"][0]["candidate_evidence_ids"])
        self.assertEqual(keep, context["criteria"][0]["evidence_ids"])
        self.assertNotIn(drop, json.dumps(payload))
        self.assertEqual({"scenario_id": "fixture"}, context["scenario_review_metadata"])
