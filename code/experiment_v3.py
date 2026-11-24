"""Freeze inputs and final candidates for the v3 course experiment."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import random

import config
from propose import billing_rejection

TAGS = ("v3_independent_1", "v3_iterative_1", "v3_independent_2", "v3_iterative_2")
COMMITMENT = Path(config.HERE).parent / "docs" / "V3_HOLDOUT.json"
EXPECTED = dict(base="CaPV0", split="A", noise=0.01, rounds=20, rounds_requested=20,
                matched_budget=True, proposer="http", gate="C4", api_calls=20,
                isolated_policies=True,
                max_diff=20, model="deepseek-flash", temperature=0.8,
                thinking="enabled", reasoning_effort="high", max_tokens=32768, smoke_n=3)


def digest(seeds):
    return hashlib.sha256(",".join(map(str, seeds)).encode()).hexdigest()


def read_text(path):
    return path.read_text(encoding="utf-8")


def write_json(path, data):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2, ensure_ascii=False)
        stream.write("\n")


def history():
    split = Path(config.HERE) / "split.json"
    data = json.loads(read_text(split))
    excluded = set(config.LEGACY_DEV["A"] + config.LEGACY_SEALED + config.BURNED_SEEDS)
    excluded.update(range(2000, 5000))
    for seeds in data["sets"].values():
        excluded.update(seeds)
    return data, excluded


def freeze_holdout(path):
    if COMMITMENT.exists() or path.exists():
        raise ValueError("A holdout commitment or seed file already exists")
    original, excluded = history()
    seeds = sorted(random.SystemRandom().sample(range(1_000_000, 1_000_000_000), 100))
    if set(seeds) & excluded:
        raise ValueError("Holdout overlaps historical evaluation seeds")
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_EXCL | os.O_CREAT, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as stream:
        json.dump(seeds, stream)
        stream.write("\n")
    write_json(COMMITMENT, dict(protocol="v3", n_seeds=len(seeds),
                               sealed_sha256=digest(seeds),
                               development_a_sha256=digest(original["sets"]["A"])))


def read_finalists(artifacts, expected_dev):
    finalists = {}
    for tag in TAGS:
        run = artifacts / "runs" / tag
        summary = json.loads(read_text(run / "summary.json"))
        search = tag.split("_")[1]
        for key, value in dict(EXPECTED, dev_hash=expected_dev, tag=tag, search=search).items():
            if summary.get(key) != value:
                raise ValueError(f"{tag}: {key} differs from the frozen protocol")
        rows = [json.loads(line) for line in read_text(run / "trace.jsonl").splitlines()]
        if [r["round"] for r in rows] != list(range(1, EXPECTED["rounds"] + 1)):
            raise ValueError(f"{tag}: trace does not contain all budgeted rounds")
        if not any(row["status"] in ("evaluated", "duplicate", "build_failed") for row in rows):
            raise ValueError(f"{tag}: the API supplied no usable responses to analyze")
        if any(row.get("api_calls") != 1 for row in rows):
            raise ValueError(f"{tag}: the trace differs from the request budget")
        if any(billing_rejection(row) for row in rows):
            raise ValueError(f"{tag}: provider billing errors interrupted the live run; "
                             "the new holdout remains sealed")
        if search == "independent":
            if any(row["base_hash"] != summary["initial_policy_hash"] for row in rows):
                raise ValueError(f"{tag}: a round departed from the shared baseline")
            eligible = [row for row in rows if row.get("eligible")]
            winner = max(eligible, key=lambda row: row["dev_cand"], default=None)
        else:
            retained = [row for row in rows if row.get("accepted")]
            winner = retained[-1] if retained else None
        selected_round = winner["round"] if winner else None
        selected_hash = winner["candidate_hash"] if winner else summary["initial_policy_hash"]
        if (summary["selected_round"], summary["final_policy_hash"]) != (selected_round, selected_hash):
            raise ValueError(f"{tag}: final selection does not match the trace")
        source = artifacts / "outbox" / f"{tag}_final.py"
        source_text = read_text(source)
        normalized = "\n".join(line.rstrip() for line in source_text.strip().splitlines())
        if hashlib.sha256(normalized.encode()).hexdigest()[:12] != summary["final_policy_hash"]:
            raise ValueError(f"{tag}: final policy does not match the run summary")
        finalists[tag] = dict(
            sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
            source_hash=summary["final_policy_hash"],
            selected_round=summary["selected_round"],
            dev_initial=summary["initial_dev_rate"], dev_final=summary["final_dev_rate"],
            noop=summary["noop"], evaluated=summary["evaluated"],
            wall_seconds=summary["wall_seconds"], usage=summary["usage"],
            usage_reported_rounds=summary["usage_reported_rounds"],
            resume=summary.get("resume"),
            proposal_failed=sum(row["status"] == "proposal_failed" for row in rows),
        )
    return finalists


def score(artifacts, private_path, commitment, finalists):
    if os.environ.get("SEALED_UNLOCK") != "1":
        raise ValueError("Scoring requires SEALED_UNLOCK=1")
    marker = artifacts / "holdout_read.json"
    if marker.exists():
        raise ValueError("The holdout has already been opened for scoring")
    seeds = json.loads(read_text(private_path))
    _, excluded = history()
    if (len(seeds) != commitment["n_seeds"] or len(set(seeds)) != len(seeds)
            or set(seeds) & excluded or digest(seeds) != commitment["sealed_sha256"]):
        raise ValueError("Private holdout does not match its frozen commitment")

    import cap_policies
    import evalx
    import make_policy
    import policy_worker

    # An exclusive marker makes this read auditable even if evaluation is interrupted.
    write_json(marker, commitment)
    results = {}
    baseline_hash = make_policy.source_hash(make_policy.base_source("CaPV0"))
    scores = {baseline_hash: sum(evalx.success_vector(
        evalx.evaluate_records(cap_policies.CaPV0(), seeds, noise=EXPECTED["noise"])))}
    for tag, finalist in finalists.items():
        policy_hash = finalist["source_hash"]
        if policy_hash not in scores:
            path = artifacts / "outbox" / f"{tag}_final.py"
            # Verify the exact body immediately before loading the frozen snapshot.
            source = path.read_bytes()
            if hashlib.sha256(source).hexdigest() != finalist["sha256"]:
                raise ValueError(f"{tag}: frozen source changed")
            evaluation = policy_worker.execute(
                dict(action="score", source=source.decode("utf-8"), seeds=seeds,
                     noise=EXPECTED["noise"]), artifacts)
            scores[policy_hash] = evaluation["success"]
        held_out = scores[policy_hash]
        sealed_gain = held_out - scores[baseline_hash]
        dev_gain = round(100 * (finalist["dev_final"] - finalist["dev_initial"]))
        results[tag] = dict(finalist, sealed_success=held_out, sealed_gain_pp=sealed_gain,
                            dev_gain_pp=dev_gain, gap_pp=sealed_gain - dev_gain)
    write_json(artifacts / "sealed_results.json",
               dict(commitment, model=EXPECTED["model"],
                    baseline_success=scores[baseline_hash], runs=results))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze-holdout", "lock-finalists", "score"))
    parser.add_argument("--private-seeds", type=Path)
    args = parser.parse_args()
    if args.stage in ("freeze-holdout", "score") and args.private_seeds is None:
        parser.error("--private-seeds is required for this stage")
    try:
        if args.stage == "freeze-holdout":
            freeze_holdout(args.private_seeds)
            return
        commitment = json.loads(read_text(COMMITMENT))
        artifacts = Path(config.ARTIFACTS)
        finalists = read_finalists(artifacts, commitment["development_a_sha256"])
        lock = artifacts / "finalists.json"
        if args.stage == "lock-finalists":
            write_json(lock, finalists)
        else:
            if finalists != json.loads(read_text(lock)):
                raise ValueError("Finalist snapshots changed after locking")
            score(artifacts, args.private_seeds, commitment, finalists)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
