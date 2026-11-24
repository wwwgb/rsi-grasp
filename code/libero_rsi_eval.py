"""Evaluate a frozen LIBERO configuration in a fresh simulator process."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys
from unittest.mock import patch

from libero_compare import protocol, protocol_receipt, read_json, write_json, write_dev_feedback

TASKS = {
    "spatial_t0": "SpatialPolicy",
    "goal_t0": "DrawerPolicy",
}
POLICY_SOURCE = Path(__file__).resolve().parents[1] / "experiments/libero-demo/demo_policy.py"


def vec(values):
    return [float(x) for x in values]


class DevDiagnostics:
    """Read simulator state for feedback without adding it to policy observations."""

    def __init__(self, env, cases):
        self.env = env
        self.cases = cases

    def __getattr__(self, name):
        return getattr(self.env, name)

    def reset_episode(self, episode, cfg):
        obs = self.env.reset_episode(episode, cfg)
        self.row = self.cases[episode["episode_id"]] = {}
        self.task = episode["task_key"]
        self.previous_grip = -1
        self.close_at = None
        self.initial = self.progress()
        if self.initial is not None:
            self.row["max_bowl_lift_mm" if self.task == "spatial_t0" else "max_drawer_travel_mm"] = 0
        return obs

    def progress(self):
        sim = self.env._env.sim
        if self.task == "spatial_t0":
            target = self.env._telemetry_targets.get("akita_black_bowl_1_main")
            return None if target is None else float(sim.data.body_xpos[target][2])
        address = self.env._telemetry_drawer_qadr
        return None if address is None else -float(sim.data.qpos[address])

    def step(self, action):
        obs, reward, done, info = self.env.step(action)
        grip = action[-1]
        if self.close_at is None and grip > 0 and self.previous_grip <= 0:
            self.close_at = obs["step"]
            self.row["close_start_eef_xyz_mm"] = [round(x * 1000, 1) for x in vec(obs["eef_pos"])]
            if self.task == "goal_t0":
                sim = self.env._env.sim
                geom, site = self.env._telemetry_handle_gid, self.env._telemetry_handle_sid
                if geom is not None or site is not None:
                    handle = sim.data.geom_xpos[geom] if geom is not None else sim.data.site_xpos[site]
                    self.row["close_start_handle_distance_mm"] = round(
                        math.dist(obs["eef_pos"], handle) * 1000, 1
                    )
        if self.close_at is not None and obs["step"] == self.close_at + 8:
            self.row["finger_separation_after_8_steps_mm"] = round(
                abs(obs["gripper_qpos"][0] - obs["gripper_qpos"][1]) * 1000, 1
            )
        if self.initial is not None:
            key = "max_bowl_lift_mm" if self.task == "spatial_t0" else "max_drawer_travel_mm"
            self.row[key] = max(self.row[key], round((self.progress() - self.initial) * 1000, 1))
        self.previous_grip = grip
        return obs, reward, done, info


def evaluate(root, task, params, out, split, label, audit_log, backend):
    protocol(root)
    sys.path[:0] = [str(root), str(POLICY_SOURCE.parent)]
    from harness import evaluate as harness

    cases = {}
    original_factory = harness.create_env_adapter

    def factory(*args, **kwargs):
        return DevDiagnostics(original_factory(*args, **kwargs), cases)

    if split != "dev" and (audit_log is None or backend != "libero"):
        raise ValueError("Sealed evaluation requires its private audit log and real backend")
    out.mkdir(parents=True, exist_ok=False)
    with patch.object(harness, "create_env_adapter",
                      factory if split == "dev" and backend == "libero" else original_factory):
        harness.run_evaluation(
            split=split, out_dir=out, env_backend=backend, perception_mode="rgbd_projection",
            policy_class="demo_policy:" + TASKS[task], policy_kwargs=json.dumps(dict(params, label=label)),
            task_filter=[task], confirm_unseal=split != "dev", sealed_log_path=audit_log,
        )
    if split == "dev":
        write_dev_feedback(out)
        feedback = read_json(out / "dev_feedback.json")
        for group in feedback["outcomes"]:
            example = group["example"]
            example.update(cases.get(example["episode_id"], {}))
        write_json(out / "dev_feedback.json", feedback)
    write_json(out / "rsi_protocol.json", protocol_receipt(root))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", type=Path, required=True)
    parser.add_argument("--task", choices=TASKS, required=True)
    parser.add_argument("--params", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--label", required=True)
    parser.add_argument("--split", choices=("dev", "sealed_id", "sealed_ood"), default="dev")
    parser.add_argument("--audit-log", type=Path)
    args = parser.parse_args()
    evaluate(args.benchmark.resolve(), args.task, read_json(args.params), args.out, args.split,
             args.label, args.audit_log, "libero")


if __name__ == "__main__":
    main()
