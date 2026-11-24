"""Evaluate trusted LIBERO policies on dev and compare aligned benchmark exports."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import accept

PIN = "b452ab36fb758ddd4f8374e563e69dbdafe6c83c"
METRICS = ("success_1_0x", "success_1_5x")
SPLITS = ("dev", "sealed_id", "sealed_ood")
SETTINGS = ("split", "env_backend", "perception_mode", "noise_sigma_mm", "sealed_sha256")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def protocol(root):
    commit = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    if commit != PIN:
        raise ValueError(f"Use the verified LIBERO harness revision {PIN}; found {commit}")
    dirty = subprocess.check_output(["git", "-C", str(root), "status", "--porcelain",
                                     "--untracked-files=normal", "--", "harness", "protocol"], text=True)
    if dirty:
        raise ValueError("The external harness and protocol must match the verified revision")
    lock = read_json(root / "protocol/splits.lock.json")
    expected = {split: {ep["episode_id"]: ep for ep in lock["splits"][split]}
                for split in SPLITS}
    return lock, expected


def protocol_receipt(root):
    return dict(revision=PIN, **{
        filename: hashlib.sha256((root / "protocol" / filename).read_bytes()).hexdigest()
        for filename in ("tasks_manifest.json", "splits.lock.json")
    })


def load_run(path):
    summary = read_json(path / "summary.json")
    records = [json.loads(line) for line in (path / "episodes.jsonl").read_text(
        encoding="utf-8").splitlines() if line.strip()]
    if not records or len(records) != summary["num_episodes"]:
        raise ValueError(f"{path}: missing episodes or summary count mismatch")
    by_id = {row["episode_id"]: row for row in records}
    if len(by_id) != len(records):
        raise ValueError(f"{path}: duplicate episode IDs")
    for row in records:
        if any(type(row[metric]) is not bool for metric in METRICS):
            raise ValueError(f"{path}: success fields must be booleans")
        if row[METRICS[0]] and not row[METRICS[1]]:
            raise ValueError(f"{path}: standard success must imply extended success")
    for metric, counter in zip(METRICS, ("success_1_0x_count", "success_1_5x_count")):
        if sum(row[metric] for row in records) != summary[counter]:
            raise ValueError(f"{path}: summary count disagrees with {metric}")
    return summary, by_id


def write_dev_feedback(out):
    summary, episodes = load_run(out)
    if summary["split"] != "dev" or any(row["split"] != "dev" for row in episodes.values()):
        raise ValueError("Policy feedback is only available for dev")
    groups = {}
    for ident, row in sorted(episodes.items()):
        if row[METRICS[0]]:
            continue
        outcome = "late_success" if row[METRICS[1]] else row["failure_cluster"]
        group = groups.setdefault((row["task_key"], outcome), {
            "task_key": row["task_key"], "outcome": outcome, "count": 0,
            "example": {key: row[key] for key in ("episode_id", "steps_taken", "macro_turns",
                                                 "sustained_success_step")},
        })
        group["count"] += 1
    write_json(out / "dev_feedback.json", {
        "policy_id": summary["policy_id"], "split": "dev", "backend": summary["env_backend"],
        "episodes": len(episodes), "standard_successes": summary["success_1_0x_count"],
        "outcomes": list(groups.values()),
    })


def paired_counts(pairs, metric):
    improved = [left["episode_id"] for left, right in pairs if not left[metric] and right[metric]]
    regressed = [left["episode_id"] for left, right in pairs if left[metric] and not right[metric]]
    return dict(episodes=len(pairs), incumbent_successes=sum(left[metric] for left, _ in pairs),
                candidate_successes=sum(right[metric] for _, right in pairs),
                improved=len(improved), regressed=len(regressed),
                improved_episode_ids=improved, regressed_episode_ids=regressed)


def compare(root, previous_path, candidate_path, methods=False, task=None):
    lock, expected = protocol(root)
    previous, a = load_run(previous_path)
    candidate, b = load_run(candidate_path)
    for setting in SETTINGS:
        if previous[setting] != candidate[setting]:
            raise ValueError(f"Run settings differ: {setting}")
    if previous["sealed_sha256"] != lock["sealed_sha256"]:
        raise ValueError("Run exports do not match the reference split lock")
    split = previous["split"]
    if split not in expected:
        raise ValueError(f"Unsupported split: {split}")
    receipt = protocol_receipt(root)
    receipts = [path / "rsi_protocol.json" for path in (previous_path, candidate_path)]
    for stamp in receipts:
        if stamp.exists() and read_json(stamp) != receipt:
            raise ValueError(f"Run protocol receipt does not match the reference: {stamp}")
    verified_protocol = all(stamp.exists() for stamp in receipts)
    if previous["control_mode"] != candidate["control_mode"] and not methods:
        raise ValueError("Control modes differ; use --compare-methods for a descriptive comparison")
    if a.keys() != b.keys():
        raise ValueError("The runs cover different episode IDs")
    cases = expected[split]
    if task is not None:
        cases = {ident: case for ident, case in cases.items() if case["task_key"] == task}
        if not cases or not a.keys() <= cases.keys():
            raise ValueError(f"Run exports do not match the requested task: {task}")
    complete = a.keys() == cases.keys()
    if split != "dev" and not complete:
        raise ValueError("Final reporting requires the entire locked split")
    grouped_tasks, grouped_axes = defaultdict(list), defaultdict(list)
    pairs = []
    for ident in sorted(a):
        case = cases.get(ident)
        pair = (a[ident], b[ident])
        if case is None or any(
            row[key] != case[key] for row in pair for key in ("task_key", "split", "ood_axis")
        ):
            raise ValueError(f"Episode metadata does not match the lock: {ident}")
        pairs.append(pair)
        grouped_tasks[case["task_key"]].append(pair)
        if case["ood_axis"]:
            grouped_axes[case["ood_axis"]].append(pair)

    def summarize(rows):
        return {metric: paired_counts(rows, metric) for metric in METRICS}

    gate = None
    if split == "dev" and complete and verified_protocol and not methods:
        accepted, info = accept.decide("C4", [int(x[METRICS[0]]) for x, _ in pairs],
                                      [int(y[METRICS[0]]) for _, y in pairs])
        gate = dict(accepted=accepted, p_value=info["p_value"], alpha=info["alpha"],
                    metric=METRICS[0])
    return dict(
        benchmark_revision=PIN, settings={key: previous[key] for key in SETTINGS},
        complete_split=a.keys() == expected[split].keys(), complete_scope=complete, task_scope=task,
        verified_protocol=verified_protocol, descriptive_methods=methods,
        incumbent={k: previous[k] for k in ("policy_id", "family", "control_mode", "cost_ledger")},
        candidate={k: candidate[k] for k in ("policy_id", "family", "control_mode", "cost_ledger")},
        overall=summarize(pairs), per_task={k: summarize(v) for k, v in grouped_tasks.items()},
        per_ood_axis={k: summarize(v) for k, v in grouped_axes.items()},
        failure_clusters={label: dict(Counter(row["failure_cluster"] for row in records.values()
                                             if not row[METRICS[1]]))
                          for label, records in (("incumbent", a), ("candidate", b))},
        c4_gate=gate,
    )


def evaluate_dev(root, out, **kwargs):
    _, expected = protocol(root)
    tasks = {row["task_key"] for row in expected["dev"].values()}
    unknown = set(kwargs.get("task_filter") or ()) - tasks
    if unknown:
        raise ValueError(f"Unknown tasks: {', '.join(sorted(unknown))}")
    out.mkdir(parents=True, exist_ok=False)
    # Load the public Python API in the benchmark's environment. The upstream CLI
    # enables unsealing internally; this entry point never requests a test split.
    sys.path.insert(0, str(root.resolve()))
    from harness.evaluate import run_evaluation

    run_evaluation(split="dev", out_dir=out, confirm_unseal=False, **kwargs)
    write_dev_feedback(out)
    write_json(out / "rsi_protocol.json", protocol_receipt(root))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", type=Path, required=True, help="Verified upstream Git checkout")
    verbs = parser.add_subparsers(dest="verb", required=True)
    runner = verbs.add_parser("run-dev", help="Run a trusted policy on the public development split")
    target = runner.add_mutually_exclusive_group(required=True)
    target.add_argument("--policy-class")
    target.add_argument("--policy-url")
    target.add_argument("--dummy-policy", choices=("zero", "random", "scripted_smoke"))
    runner.add_argument("--policy-kwargs", help="JSON kwargs for the local strategy class")
    runner.add_argument("--backend", choices=("mock", "libero"), required=True)
    runner.add_argument("--perception-mode", choices=("rgbd_projection", "noisy_keypoints"),
                        default="rgbd_projection")
    runner.add_argument("--tasks", nargs="+")
    runner.add_argument("--limit", type=int)
    runner.add_argument("--save-videos", action="store_true", help="Save dual-view MP4 rollouts")
    runner.add_argument("--save-keyframes", action="store_true", help="Save PNG keyframes")
    runner.add_argument("--out", type=Path, required=True)
    smoke = verbs.add_parser("smoke", help="Run and compare two mock policies across all four tasks")
    smoke.add_argument("--out", type=Path, required=True)
    pair = verbs.add_parser("compare", help="Compare two existing exports without running simulation")
    pair.add_argument("--incumbent", type=Path, required=True)
    pair.add_argument("--candidate", type=Path, required=True)
    pair.add_argument("--compare-methods", action="store_true", help="Descriptive comparison, including mixed controls")
    pair.add_argument("--task", help="Explicit task scope for a complete single-task comparison")
    pair.add_argument("--out", type=Path)
    args = parser.parse_args()
    root = args.benchmark.resolve()
    try:
        if args.verb == "run-dev":
            if args.limit is not None and args.limit <= 0:
                raise ValueError("--limit must be positive")
            if args.policy_kwargs is not None and args.policy_class is None:
                raise ValueError("--policy-kwargs requires --policy-class")
            if args.dummy_policy and args.backend != "mock":
                raise ValueError("Dummy policies are reserved for mock smoke testing")
            if (args.save_videos or args.save_keyframes) and args.backend != "libero":
                raise ValueError("Video and keyframe recording require the LIBERO backend")
            evaluate_dev(root, args.out, env_backend=args.backend, policy_class=args.policy_class,
                         policy_url=args.policy_url, policy_kwargs=args.policy_kwargs,
                         dummy_policy=args.dummy_policy, perception_mode=args.perception_mode,
                         task_filter=args.tasks, limit=args.limit,
                         save_videos=args.save_videos, save_keyframes=args.save_keyframes)
            return
        if args.verb == "smoke":
            args.out.mkdir(parents=True, exist_ok=False)
            incumbent, candidate = args.out / "incumbent", args.out / "candidate"
            for path, policy in ((incumbent, "zero"), (candidate, "scripted_smoke")):
                evaluate_dev(root, path, env_backend="mock", perception_mode="noisy_keypoints",
                             dummy_policy=policy)
            result = compare(root, incumbent, candidate)
            write_json(args.out / "comparison.json", result)
        else:
            result = compare(root, args.incumbent, args.candidate, args.compare_methods, task=args.task)
            if args.out:
                with args.out.open("x", encoding="utf-8") as stream:
                    json.dump(result, stream, indent=2, ensure_ascii=False)
                    stream.write("\n")
        print(json.dumps(result, indent=2, ensure_ascii=False))
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(2, f"LIBERO comparison: {error}\n")


if __name__ == "__main__":
    main()
