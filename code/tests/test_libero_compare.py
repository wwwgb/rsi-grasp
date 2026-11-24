"""Check pairing and split boundaries without a simulator."""

import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import libero_compare as bench


class LiberoComparisonTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.receipt = {"revision": bench.PIN}
        self.expected = {
            split: {f"{split}_{i}": dict(task_key="spatial_t0", split=split, ood_axis=axis)
                    for i in range(6)}
            for split, axis in (("dev", None), ("sealed_ood", "camera_visual"))
        }
        lock_check = patch.object(bench, "protocol", return_value=(
            {"sealed_sha256": "test-hash"}, self.expected
        ))
        receipt_check = patch.object(bench, "protocol_receipt", return_value=self.receipt)
        for check in (lock_check, receipt_check):
            check.start()
            self.addCleanup(check.stop)

    def make_run(self, name, split="dev", success=False, late=False, reverse=False,
                 count=6, mode="osc_delta_eef", receipt=True, backend="mock"):
        path = self.root / name
        path.mkdir()
        rows = [dict(case, episode_id=ident, success_1_0x=success,
                     success_1_5x=success or late, failure_cluster="success" if success or late else "timeout",
                     steps_taken=8, macro_turns=2, sustained_success_step=8 if success or late else None)
                for ident, case in list(self.expected[split].items())[:count]]
        if reverse:
            rows.reverse()
        (path / "episodes.jsonl").write_text(
            "".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8"
        )
        bench.write_json(path / "summary.json", dict(
            policy_id=name, family="agentic", control_mode=mode, split=split, env_backend=backend,
            perception_mode="rgbd_projection", noise_sigma_mm=10, sealed_sha256="test-hash",
            num_episodes=count, success_1_0x_count=count if success else 0,
            success_1_5x_count=count if success or late else 0, cost_ledger={},
        ))
        if receipt:
            bench.write_json(path / "rsi_protocol.json", self.receipt)
        return path

    def test_shuffled_dev_pairs_can_use_gate(self):
        previous = self.make_run("previous")
        candidate = self.make_run("candidate", success=True, reverse=True)
        result = bench.compare(self.root, previous, candidate)
        self.assertEqual(result["overall"]["success_1_0x"]["improved"], 6)
        self.assertEqual(result["overall"]["success_1_0x"]["improved_episode_ids"], list(self.expected["dev"]))
        self.assertTrue(result["c4_gate"]["accepted"])

    def test_partial_or_external_dev_cannot_use_gate(self):
        for count, receipt in ((2, True), (6, False)):
            with self.subTest(count=count, receipt=receipt):
                previous = self.make_run(f"previous_{count}", count=count)
                candidate = self.make_run(f"candidate_{count}", count=count, receipt=receipt)
                self.assertIsNone(bench.compare(self.root, previous, candidate)["c4_gate"])

    def test_sealed_reports_by_axis_and_requires_complete_split(self):
        previous = self.make_run("previous", split="sealed_ood")
        candidate = self.make_run("candidate", split="sealed_ood", success=True)
        result = bench.compare(self.root, previous, candidate)
        self.assertEqual(result["per_ood_axis"]["camera_visual"]["success_1_5x"]["improved"], 6)
        self.assertIsNone(result["c4_gate"])
        with self.assertRaisesRegex(ValueError, "only available for dev"):
            bench.write_dev_feedback(candidate)
        a = self.make_run("short_a", split="sealed_ood", count=2)
        b = self.make_run("short_b", split="sealed_ood", count=2)
        with self.assertRaisesRegex(ValueError, "entire locked split"):
            bench.compare(self.root, a, b)

    def test_control_and_backend_mismatches(self):
        previous = self.make_run("previous")
        other_mode = self.make_run("other_mode", mode="abs_joint_pos")
        with self.assertRaisesRegex(ValueError, "Control modes differ"):
            bench.compare(self.root, previous, other_mode)
        self.assertIsNone(bench.compare(self.root, previous, other_mode, methods=True)["c4_gate"])
        other_backend = self.make_run("other_backend", backend="libero")
        with self.assertRaisesRegex(ValueError, "env_backend"):
            bench.compare(self.root, previous, other_backend, methods=True)

    def test_different_episode_ids_are_rejected(self):
        previous = self.make_run("previous", count=2)
        candidate = self.make_run("candidate", count=2)
        episodes = candidate / "episodes.jsonl"
        episodes.write_text(episodes.read_text().replace("dev_1", "dev_4"), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "different episode IDs"):
            bench.compare(self.root, previous, candidate)

    def test_feedback_groups_late_successes(self):
        candidate = self.make_run("candidate", late=True, reverse=True)
        bench.write_dev_feedback(candidate)
        feedback = bench.read_json(candidate / "dev_feedback.json")
        self.assertEqual(feedback["standard_successes"], 0)
        self.assertEqual(len(feedback["outcomes"]), 1)
        self.assertEqual(feedback["outcomes"][0]["outcome"], "late_success")
        self.assertEqual(feedback["outcomes"][0]["count"], 6)
        self.assertEqual(feedback["outcomes"][0]["example"]["episode_id"], "dev_0")
