"""Regression checks for the two LIBERO search conditions and task scope."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import libero_compare
import libero_rsi as rsi


class LiberoRSITest(unittest.TestCase):
    def test_score_stops_before_evaluation_if_policy_lock_changed(self):
        with tempfile.TemporaryDirectory() as directory, patch.multiple(
            rsi, protocol=lambda _: ({}, {}), protocol_receipt=lambda _: {},
        ):
            out = Path(directory).resolve()
            exp = rsi.Experiment(out, out)
            rsi.write_json(out / "finalists.json", {"parameters": {"tilt_degrees": -90}})
            with patch.object(exp, "finalist_content", return_value={"parameters": {"tilt_degrees": -75}}), patch.object(
                exp, "evaluate"
            ) as evaluate:
                with self.assertRaisesRegex(ValueError, "no longer matches"):
                    exp.score("sealed_id", 2)
                evaluate.assert_not_called()

    def test_candidate_rejects_bools_and_out_of_schema_values(self):
        base = rsi.DEFAULTS["spatial_t0"]
        for name, value in (("close_steps", True), ("close_steps", 18.0),
                            ("grip_height", float("nan")), ("grip_height", 1.2),
                            ("label", "arbitrary"), ("close_steps", base["close_steps"])):
            with self.subTest(name=name, value=value), self.assertRaises(ValueError):
                rsi.candidate_params("spatial_t0", base, dict(parameter=name, value=value, rationale="test"))
        result = rsi.candidate_params(
            "spatial_t0", base, dict(parameter="close_steps", value=20, rationale="stabilize closure")
        )
        self.assertEqual(result, dict(base, close_steps=20))

    def test_explicit_scope_and_search_carry_forward(self):
        task = "spatial_t0"
        other = "goal_t0"
        cases = {
            split: {f"{name}-{i}": dict(episode_id=f"{name}-{i}", task_key=name, split=split, ood_axis=None)
                    for name in (task, other) for i in range(9)}
            for split in ("dev", "sealed_id")
        }
        receipt = {"revision": "test"}
        benchmark = {"sealed_sha256": "test"}, cases
        with tempfile.TemporaryDirectory() as directory, patch.multiple(
            libero_compare, protocol=lambda _: benchmark, protocol_receipt=lambda _: receipt,
        ), patch.multiple(rsi, protocol=lambda _: benchmark, protocol_receipt=lambda _: receipt):
            out = Path(directory).resolve()
            exp = rsi.Experiment(out, out)
            exp.initialize(0)

            def export(path, successes, split="dev", limit=9):
                path.mkdir(parents=True, exist_ok=True)
                records = list(exp.task_cases(task, split).values())[:limit]
                rows = [dict(case, success_1_0x=i < successes, success_1_5x=i < successes,
                             failure_cluster="success" if i < successes else "timeout")
                        for i, case in enumerate(records)]
                (path / "episodes.jsonl").write_text(
                    "".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8"
                )
                rsi.write_json(path / "summary.json", dict(
                    policy_id=path.name, family="rsi", control_mode="osc_delta_eef", split=split,
                    env_backend="libero", perception_mode="rgbd_projection", noise_sigma_mm=10,
                    sealed_sha256="test", num_episodes=len(rows), success_1_0x_count=successes,
                    success_1_5x_count=successes, cost_ledger={},
                ))
                rsi.write_json(path / "rsi_protocol.json", receipt)
                rsi.write_json(path / "dev_feedback.json", {"successes": successes})
                return path

            base = export(out / "baseline", 1)
            winner = export(out / "winner", 7)
            self.assertIsNone(libero_compare.compare(out, base, winner)["c4_gate"])
            scoped = libero_compare.compare(out, base, winner, task=task)
            self.assertTrue(scoped["complete_scope"])
            self.assertFalse(scoped["complete_split"])
            self.assertTrue(scoped["c4_gate"]["accepted"])
            self.assertIsNone(libero_compare.compare(out, export(out/"short-a", 0, limit=2),
                                                    export(out/"short-b", 0, limit=2), task=task)["c4_gate"])
            with self.assertRaisesRegex(ValueError, "requested task"):
                libero_compare.compare(out, base, winner, task=other)
            holdout = [export(out / name, n, split="sealed_id") for name, n in (("id-a", 1), ("id-b", 7))]
            self.assertIsNone(libero_compare.compare(out, *holdout, task=task)["c4_gate"])

            manifest = {"rounds": 2, "bounds": rsi.PARAMETERS,
                        "baselines": {task: {"params": rsi.DEFAULTS[task], "result": "baseline"}}}
            for method in rsi.METHODS:
                prompts = []

                def proposer(_key, prompt):
                    prompts.append(prompt)
                    name, value = ("grip_height", 0.94) if len(prompts) == 1 else ("rim_offset", 0.05)
                    return {"response": {"choices": [{"message": {"content": json.dumps(
                        dict(parameter=name, value=value, rationale="test")
                    )}}]}}

                with patch.object(rsi, "request_flash", side_effect=proposer), patch.object(
                    exp, "evaluate", side_effect=lambda slot, *_: winner if slot.name == "round-01" else base
                ):
                    first = exp.trajectory(manifest, task, method, 1, "unused")
                    resumed = exp.trajectory(manifest, task, method, 1, "unused")
                self.assertEqual(first, resumed)
                self.assertEqual(len(prompts), 2)
                self.assertEqual(prompts[1]["reference"]["grip_height"],
                                 0.94 if method == "c4" else rsi.DEFAULTS[task]["grip_height"])
                self.assertEqual(first["params"]["grip_height"], 0.94)


if __name__ == "__main__":
    unittest.main()
