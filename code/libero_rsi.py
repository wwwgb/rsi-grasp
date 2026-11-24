"""Run the matched-budget LIBERO RSI experiment on a locked task scope."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import fcntl
from getpass import getpass
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from threading import Lock
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from libero_compare import compare, load_run, protocol, protocol_receipt, read_json, write_json
from libero_rsi_eval import POLICY_SOURCE, TASKS

METHODS = ("independent", "c4")
REPEATS = (1, 2)
MODEL = "deepseek-flash"
MAX_TOKENS = 800
MAX_DEVELOPMENT = 2000
# The exact gate needs at least six net gains. Leave room for two accepted steps.
DEV_HEADROOM = 12
PARAMETERS = {
    "spatial_t0": {
        "grip_height": (0.930, 0.975),
        "rim_offset": (0.025, 0.065),
        "close_steps": (8, 30),
        "lift_height": (1.04, 1.16),
        "release_height": (0.945, 1.005),
    },
    "goal_t0": {
        "approach_clearance": (0.045, 0.155),
        "tilt_degrees": (-110, 0),
        "handle_z": (0.995, 1.050),
        "pull_yaw": (-20, 20),
        "pull": (0.135, 0.205),
    },
}
DEFAULTS = {
    "spatial_t0": dict(horizontal_axis=1, center_mode=1, grip_height=0.950,
                       rim_offset=0.040, close_steps=15, lift_height=1.07, release_height=0.965),
    "goal_t0": dict(handle_y=-0.133, approach_clearance=0.115, tilt_degrees=-75,
                    handle_z=1.015, pull_yaw=0, pull=0.165),
}
PREFLIGHT = {
    "spatial_t0": (("height950", {}), ("height954", {"grip_height": 0.954}),
                   ("height956", {"grip_height": 0.956})),
    "goal_t0": (("tilt75", {}), ("tilt90-short-pull", {"tilt_degrees": -90, "pull": 0.151}),
                ("raised-handle", {"tilt_degrees": -90, "handle_z": 1.028, "pull": 0.151}),
                ("tilt55", {"tilt_degrees": -55})),
}
DRAWER_BRACKET = (
    ("tilt60", {"tilt_degrees": -60}),
    ("tilt65", {"tilt_degrees": -65}),
    ("tilt70", {"tilt_degrees": -70}),
    ("pull141", {"pull": 0.141}),
)
DRAWER_FINE_BRACKET = (
    ("tilt59p5", {"tilt_degrees": -59.5}),
    ("tilt59", {"tilt_degrees": -59}),
    ("tilt58", {"tilt_degrees": -58}),
)
DESCRIPTIONS = {
    "spatial_t0": (
        "Put the black bowl between the plate and ramekin onto the plate. The fixed controller "
        "uses RGB-D to estimate the bowl centre, approaches the rim, descends to grip_height, "
        "closes for close_steps, lifts and carries at lift_height, and opens at release_height. "
        "rim_offset shifts the grab and drop waypoints along the fingers' closing axis."
    ),
    "goal_t0": (
        "Pull open the middle drawer. The fixed controller tilts its wrist about world X, "
        "descends in front of the cabinet with approach_clearance, reaches the handle at handle_z, "
        "closes, then retracts by pull metres. pull_yaw is measured from world positive Y "
        "towards positive X."
    ),
}
# Grasp-axis and perception choices are fixed for both methods.
SYSTEM = (
    "Improve this LIBERO simulator controller using the development measurements provided. "
    "Return a JSON object with exactly parameter, value, and rationale. Modify one allowed numeric "
    "parameter to a different value. Use only the permitted range and explain which failure it targets. "
    "Lengths are metres, angles are degrees, and close_steps is an integer."
)
ROUND_FILES = ("summary.json", "episodes.jsonl", "dev_feedback.json", "rsi_protocol.json")
CODE = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def atomic_json(path, value):
    temp = path.with_suffix(path.suffix + ".tmp")
    write_json(temp, value)
    temp.replace(path)


def file_receipts(paths):
    return {path.name: digest(path) for path in paths}


def validate_change(task, name, value):
    limits = PARAMETERS[task].get(name)
    if limits is None or type(value) not in (float, int) or not limits[0] <= value <= limits[1]:
        raise ValueError("Parameter or proposed value is outside the frozen schema")
    if name == "close_steps" and type(value) is not int:
        raise ValueError("close_steps must be an integer")
    return value if name == "close_steps" else float(value)


def probe_params(task, overrides):
    if not isinstance(overrides, dict):
        raise ValueError("Probe overrides must be a JSON object")
    return dict(DEFAULTS[task], **{name: validate_change(task, name, value)
                                  for name, value in overrides.items()})


def candidate_params(task, reference, proposal):
    if not isinstance(proposal, dict) or proposal.keys() != {"parameter", "value", "rationale"}:
        raise ValueError("Expected exactly parameter, value and rationale")
    name, rationale = proposal["parameter"], proposal["rationale"]
    if not isinstance(name, str) or not isinstance(rationale, str) or not rationale.strip():
        raise ValueError("Parameter and rationale must be nonempty strings")
    value = validate_change(task, name, proposal["value"])
    if value == reference[name]:
        raise ValueError("Proposal leaves the current setting unchanged")
    return dict(reference, **{name: value})


def request_flash(key, prompt):
    body = {
        "model": MODEL, "max_tokens": MAX_TOKENS, "thinking": {"type": "disabled"},
        "response_format": {"type": "json_object"},
        "messages": [{"role": "system", "content": SYSTEM},
                     {"role": "user", "content": json.dumps(prompt, ensure_ascii=False)}],
    }
    req = Request("https://api.deepseek.com/chat/completions", data=json.dumps(body).encode(),
                  headers={"Content-Type": "application/json", "Authorization": "Bearer " + key})
    try:
        with urlopen(req, timeout=100) as stream:
            return {"response": json.load(stream)}
    except HTTPError as error:
        return {"error": f"HTTP {error.code}"}
    except (URLError, TimeoutError, OSError, ValueError) as error:
        return {"error": type(error).__name__}


class Experiment:
    def __init__(self, benchmark, out):
        self.benchmark = benchmark.resolve()
        self.out = out.resolve()
        self.lock, self.cases = protocol(self.benchmark)
        self.receipt = protocol_receipt(self.benchmark)
        self.budget_lock = Lock()

    @contextmanager
    def exclusive(self):
        self.out.mkdir(parents=True, exist_ok=True)
        with (self.out / ".run.lock").open("a") as stream:
            try:
                fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise ValueError("Another operation is active in this experiment directory") from None
            yield

    def sources(self):
        paths = [POLICY_SOURCE, Path(__file__), *(CODE / name for name in
                 ("libero_rsi_eval.py", "libero_compare.py", "accept.py", "stats.py"))]
        return file_receipts(paths)

    def initialize(self, prior):
        if not 0 <= prior < MAX_DEVELOPMENT or (self.out / "budget.json").exists():
            raise ValueError("Prior development count must fit the budget and initialization is one-time")
        atomic_json(self.out / "budget.json", {"prior_episodes": prior, "reservations": []})

    def budget(self):
        return read_json(self.out / "budget.json")

    def remaining(self):
        ledger = self.budget()
        return MAX_DEVELOPMENT - ledger["prior_episodes"] - sum(
            item["episodes"] for item in ledger["reservations"]
        )

    def reserve(self, count, attempt):
        with self.budget_lock:
            if self.remaining() < count:
                raise ValueError("Development budget exhausted, including reserved interrupted attempts")
            ledger = self.budget()
            ledger["reservations"].append({"episodes": count, "attempt": str(attempt.relative_to(self.out))})
            atomic_json(self.out / "budget.json", ledger)

    def task_cases(self, task, split):
        return {ident: row for ident, row in self.cases[split].items() if row["task_key"] == task}

    def check_result(self, path, task, split):
        summary, rows = load_run(path)
        expected = self.task_cases(task, split)
        if rows.keys() != expected.keys() or any(
            any(row[field] != expected[ident][field] for field in ("split", "task_key", "ood_axis"))
            for ident, row in rows.items()
        ):
            raise ValueError("Result does not cover the exact locked task cases")
        settings = (summary["split"], summary["env_backend"], summary["perception_mode"],
                    summary["control_mode"], summary["sealed_sha256"])
        if settings != (split, "libero", "rgbd_projection", "osc_delta_eef", self.lock["sealed_sha256"]):
            raise ValueError("Unexpected evaluator settings")
        if read_json(path / "rsi_protocol.json") != self.receipt:
            raise ValueError("Evaluator output has a different protocol hash")
        return summary

    def evaluate(self, slot, task, params, split="dev"):
        slot.mkdir(parents=True, exist_ok=True)
        marker = slot / "completed.json"
        if marker.exists():
            completed = read_json(marker)
            result = slot / completed["attempt"] / "result"
            if completed["params"] != params or completed["split"] != split:
                raise ValueError("Attempt configuration differs from the previous completed run")
            self.check_result(result, task, split)
            return result
        previous = sorted(slot.glob("attempt-*"))
        if previous and (previous[-1] / "result/rsi_protocol.json").exists():
            result = previous[-1] / "result"
            if read_json(previous[-1] / "params.json") != params:
                raise ValueError("Recovered attempt has different parameters")
            self.check_result(result, task, split)
            atomic_json(marker, {"attempt": previous[-1].name, "params": params, "split": split})
            return result
        attempt = slot / f"attempt-{len(previous) + 1:03}"
        attempt.mkdir()
        config = attempt / "params.json"
        write_json(config, params)
        result = attempt / "result"
        cmd = [sys.executable, "-B", str(CODE / "libero_rsi_eval.py"),
               "--benchmark", str(self.benchmark), "--task", task, "--split", split,
               "--params", str(config), "--out", str(result), "--label", slot.name]
        if split == "dev":
            self.reserve(len(self.task_cases(task, split)), attempt)
        else:
            cmd += ["--audit-log", str(attempt / "sealed_access.log")]
        # The simulator never needs the proposal credential.
        env = {name: val for name, val in os.environ.items()
               if name not in ("RSI_API_KEY", "DEEPSEEK_API_KEY")}
        with (attempt / "evaluation.log").open("w", encoding="utf-8") as log:
            subprocess.run(cmd, env=env, stdout=log, stderr=subprocess.STDOUT, check=True)
        self.check_result(result, task, split)
        atomic_json(marker, {"attempt": attempt.name, "params": params, "split": split})
        return result

    def probe(self, task, name, overrides):
        if (self.out / "frozen.json").exists():
            raise ValueError("Finish baseline probing before freezing")
        if not name.replace("-", "").replace("_", "").isalnum():
            raise ValueError("Probe name must use letters, digits, hyphens or underscores")
        path = self.evaluate(self.out / "probes" / task / name, task, probe_params(task, overrides))
        summary = self.check_result(path, task, "dev")
        return {"result": str(path), "successes": summary["success_1_0x_count"]}

    def preflight(self):
        def assess(task, candidate):
            name, overrides = candidate
            outcome = self.probe(task, name, overrides)
            print(json.dumps({"task": task, "name": name, **outcome}), flush=True)
            return name if 1 <= outcome["successes"] <= len(self.task_cases(task, "dev")) - DEV_HEADROOM else None

        def choose(task):
            for candidate in PREFLIGHT[task]:
                selected = assess(task, candidate)
                if selected:
                    return selected
            if task == "goal_t0":
                for bracket in (DRAWER_BRACKET, DRAWER_FINE_BRACKET):
                    with ThreadPoolExecutor(max_workers=len(bracket)) as pool:
                        eligible = list(pool.map(lambda candidate: assess(task, candidate), bracket))
                    for name in eligible:
                        if name:
                            return name
            raise ValueError(f"No predeclared starter passed for {task}; inspect probes before freezing")

        with ThreadPoolExecutor(max_workers=len(TASKS)) as pool:
            return dict(zip(TASKS, pool.map(choose, TASKS)))

    def freeze(self, spatial, goal, rounds):
        frozen = self.out / "frozen.json"
        if frozen.exists() or not 1 <= rounds <= 8:
            raise ValueError("Freeze once, with between 1 and 8 requests per trajectory")
        manifest = dict(rounds=rounds, model=MODEL, max_tokens=MAX_TOKENS, system=SYSTEM,
                        bounds={task: {name: list(bounds) for name, bounds in mapping.items()}
                                for task, mapping in PARAMETERS.items()},
                        protocol=self.receipt, sources=self.sources(), baselines={})
        required = sum(len(self.task_cases(task, "dev")) for task in TASKS) * len(METHODS) * len(REPEATS) * rounds
        if self.remaining() < required:
            raise ValueError(f"Remaining development budget does not cover {required} candidate episodes")
        for task, name in zip(TASKS, (spatial, goal)):
            path = self.out / "probes" / task / name
            if path.resolve().parent != (self.out / "probes" / task).resolve():
                raise ValueError("Choose a baseline by probe name")
            item = read_json(path / "completed.json")
            result = path / item["attempt"] / "result"
            summary = self.check_result(result, task, "dev")
            count = summary["success_1_0x_count"]
            if not 1 <= count <= summary["num_episodes"] - DEV_HEADROOM:
                raise ValueError(f"Baseline for {task} must show partial success and {DEV_HEADROOM} possible gains")
            manifest["baselines"][task] = {
                "params": item["params"], "result": str(result.relative_to(self.out)),
                "receipts": file_receipts(result / name for name in ROUND_FILES),
            }
        atomic_json(frozen, manifest)

    def frozen(self):
        manifest = read_json(self.out / "frozen.json")
        if manifest["protocol"] != self.receipt or manifest["sources"] != self.sources():
            raise ValueError("Current code or benchmark disagrees with the frozen manifest")
        for item in manifest["baselines"].values():
            result = self.out / item["result"]
            if file_receipts(result / name for name in ROUND_FILES) != item["receipts"]:
                raise ValueError("A frozen baseline export changed")
        return manifest

    def trajectory(self, manifest, task, method, repeat, key):
        directory = self.out / "trajectories" / task / method / str(repeat)
        directory.mkdir(parents=True, exist_ok=True)
        baseline = manifest["baselines"][task]
        params, selected = baseline["params"], baseline["result"]
        used = [params]
        history = []
        best_score = -1
        for number in range(1, manifest["rounds"] + 1):
            slot = directory / f"round-{number:02}"
            slot.mkdir(exist_ok=True)
            decision = slot / "decision.json"
            if not decision.exists():
                ref_params, ref_result = (baseline["params"], baseline["result"]) if method == "independent" else (params, selected)
                prompt_file = slot / "prompt.json"
                reply_file = slot / "reply.json"
                if not prompt_file.exists():
                    prompt = dict(task=task, controller=DESCRIPTIONS[task], reference=ref_params,
                                  allowed=manifest["bounds"][task],
                                  feedback=read_json(self.out / ref_result / "dev_feedback.json"),
                                  recent_rejections=history[-4:] if method == "c4" else [])
                    atomic_json(prompt_file, prompt)
                    atomic_json(reply_file, request_flash(key, prompt))
                elif not reply_file.exists():
                    atomic_json(reply_file, {"error": "Interrupted after request reservation"})
                attempt = read_json(reply_file)
                row = {"round": number, "accepted": False}
                if "error" in attempt:
                    row["reason"] = attempt["error"]
                    if row["reason"] in ("HTTP 401", "HTTP 402", "HTTP 403"):
                        # Preserve the charged request, then let the operator fix credentials.
                        atomic_json(decision, row)
                        raise ValueError(f"DeepSeek authorization or balance blocked the run: {row['reason']}")
                else:
                    reply = attempt["response"]
                    row.update(model=reply.get("model"), usage=reply.get("usage"))
                    try:
                        proposal = json.loads(reply["choices"][0]["message"]["content"])
                        variant = candidate_params(task, ref_params, proposal)
                    except (ValueError, KeyError, IndexError, TypeError) as error:
                        row["reason"] = f"invalid proposal: {error}"
                    else:
                        row["params"] = variant
                        row["reason"] = "duplicate candidate"
                        if variant not in used:
                            result = self.evaluate(slot, task, variant)
                            comparison = compare(self.benchmark, self.out / ref_result, result, task=task)
                            gate = comparison["c4_gate"]
                            if gate is None:
                                raise ValueError("Candidate evaluation produced no C4 decision")
                            atomic_json(slot / "comparison.json", comparison)
                            row.update(accepted=gate["accepted"], result=str(result.relative_to(self.out)),
                                       standard_successes=comparison["overall"]["success_1_0x"]["candidate_successes"],
                                       reason="C4 passed" if gate["accepted"] else "C4 rejected")
                atomic_json(decision, row)
                print(f"{task} {method} {repeat} round {number}: {row['reason']}", flush=True)
            row = read_json(decision)
            if "params" in row:
                used.append(row["params"])
            if row["accepted"]:
                if method == "c4" or row["standard_successes"] > best_score:
                    best_score = row["standard_successes"]
                    params, selected = row["params"], row["result"]
            else:
                item = {field: row[field] for field in ("round", "reason", "params") if field in row}
                if (slot / "comparison.json").exists():
                    detail = read_json(slot / "comparison.json")
                    item["paired_flips"] = {name: detail["overall"]["success_1_0x"][name]
                                            for name in ("improved", "regressed")}
                history.append(item)
        final = {"params": params, "development_result": selected}
        atomic_json(directory / "final.json", final)
        return final

    def search(self, jobs, key):
        manifest = self.frozen()
        if (self.out / "finalists.json").exists():
            raise ValueError("Final policies are already locked")
        with ThreadPoolExecutor(max_workers=jobs) as pool:
            futures = [pool.submit(self.trajectory, manifest, task, method, repeat, key)
                       for task in TASKS for method in METHODS for repeat in REPEATS]
            for future in futures:
                future.result()

    def finalist_content(self):
        manifest = self.frozen()
        finalists = {}
        for task in TASKS:
            finalists[task] = {"baseline": manifest["baselines"][task]["params"]}
            for method in METHODS:
                for repeat in REPEATS:
                    directory = self.out / "trajectories" / task / method / str(repeat)
                    final = read_json(directory / "final.json")
                    if len(list(directory.glob("round-*/decision.json"))) != manifest["rounds"]:
                        raise ValueError(f"Incomplete trajectory: {directory}")
                    finalists[task][f"{method}-{repeat}"] = final["params"]
        return {"frozen_sha256": digest(self.out / "frozen.json"), "parameters": finalists}

    def lock_finalists(self):
        target = self.out / "finalists.json"
        content = self.finalist_content()
        if target.exists() and read_json(target) != content:
            raise ValueError("Final policies have changed since lock")
        atomic_json(target, content)

    def score(self, split, jobs):
        manifest = read_json(self.out / "finalists.json")
        if manifest != self.finalist_content():
            raise ValueError("Finalist lock no longer matches the frozen trajectories")
        output = self.out / split
        with ThreadPoolExecutor(max_workers=jobs) as pool:
            results = {
                (task, label): pool.submit(self.evaluate, output / task / label, task, params, split)
                for task, configs in manifest["parameters"].items() for label, params in configs.items()
            }
        report = {}
        for task, configs in manifest["parameters"].items():
            task_report = report[task] = {}
            base = results[task, "baseline"].result()
            for label in configs:
                current = results[task, label].result()
                task_report[label] = compare(self.benchmark, base, current, task=task)
        atomic_json(output / "comparisons.json", report)
        table = {}
        for task, comparisons in report.items():
            table[task] = {
                label: {name: comparison["overall"]["success_1_0x"][name]
                        for name in ("episodes", "candidate_successes", "improved", "regressed")}
                for label, comparison in comparisons.items()
            }
        atomic_json(output / "scores.json", table)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    verbs = parser.add_subparsers(dest="action", required=True)
    init = verbs.add_parser("init")
    init.add_argument("--prior-dev", required=True, type=int)
    probe = verbs.add_parser("probe")
    probe.add_argument("--task", choices=TASKS, required=True)
    probe.add_argument("--name", required=True)
    probe.add_argument("--params", default="{}", help="JSON object of overrides")
    verbs.add_parser("preflight", help="Try predeclared starting configurations for both tasks")
    freeze = verbs.add_parser("freeze")
    freeze.add_argument("--spatial", required=True, help="Preflight probe name")
    freeze.add_argument("--goal", required=True, help="Preflight probe name")
    freeze.add_argument("--rounds", type=int, default=8)
    search = verbs.add_parser("search")
    search.add_argument("--jobs", type=int, choices=range(1, 9), default=2)
    verbs.add_parser("lock")
    score = verbs.add_parser("score")
    score.add_argument("--split", choices=("sealed_id", "sealed_ood"), default="sealed_id")
    score.add_argument("--confirm-unseal", action="store_true", required=True)
    score.add_argument("--jobs", type=int, choices=range(1, 9), default=2)
    args = parser.parse_args()
    try:
        exp = Experiment(args.benchmark, args.out)
        with exp.exclusive():
            if args.action == "init":
                exp.initialize(args.prior_dev)
            elif args.action == "probe":
                print(json.dumps(exp.probe(args.task, args.name, json.loads(args.params))))
            elif args.action == "preflight":
                print(json.dumps(exp.preflight()))
            elif args.action == "freeze":
                exp.freeze(args.spatial, args.goal, args.rounds)
            elif args.action == "search":
                key = os.environ.get("RSI_API_KEY") or getpass("DeepSeek API key: ")
                exp.search(args.jobs, key)
            elif args.action == "lock":
                exp.lock_finalists()
            else:
                exp.score(args.split, args.jobs)
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(2, f"LIBERO RSI: {error}\n")


if __name__ == "__main__":
    main()
