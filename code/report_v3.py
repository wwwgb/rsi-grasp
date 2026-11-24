"""Create the course results table from the recorded finals and round traces."""
import argparse
from collections import Counter
import hashlib
import json
from math import isclose
from pathlib import Path
from statistics import mean

import accept

LABELS = {"independent": "Independent", "iterative": "Iterative C4"}
PRICING = "https://api-docs.deepseek.com/quick_start/pricing/"
OFF_PEAK_USD_PER_MILLION = {
    "deepseek-flash": (0.003, 0.15, 0.60),
    "deepseek-v4-pro": (0.022, 0.66, 1.98),
}


def cost_bounds(rows, model):
    """Estimated USD bounds from the provider's November 19 rate card."""
    off_peak = 0
    rates = OFF_PEAK_USD_PER_MILLION.get(model)
    if rates is None:
        return None
    for row in rows:
        usage = row.get("usage", {})
        if not usage:
            continue
        hits = usage.get("prompt_cache_hit_tokens")
        misses = usage.get("prompt_cache_miss_tokens")
        output = usage.get("completion_tokens")
        if hits is None or misses is None or output is None:
            return None
        off_peak += hits * rates[0] + misses * rates[1] + output * rates[2]
    return (off_peak / 1e6, 2 * off_peak / 1e6) if any(row.get("usage") for row in rows) else None


def verify_run(artifacts, tag, run, rows, baseline, n_seeds):
    if [row["round"] for row in rows] != list(range(1, 21)):
        raise ValueError(f"{tag}: the trace must contain 20 rounds")
    if any(row.get("api_calls") != 1 for row in rows):
        raise ValueError(f"{tag}: unexpected API request count")
    _, search, _ = tag.split("_")
    winner = None
    for row in rows:
        if row["status"] != "evaluated":
            continue
        eligible, info = accept.decide("C4", row["vec_prev"], row["vec_cand"])
        if eligible != row["eligible"] or not isclose(info["p_value"], row["p_value"]):
            raise ValueError(f"{tag}: gate replay differs in round {row['round']}")
        if (row["accepted"] != (eligible and search == "iterative")
                or info["rate_cand"] != row["dev_cand"] or info["rate_prev"] != row["dev_prev"]):
            raise ValueError(f"{tag}: recorded outcome differs in round {row['round']}")
        if eligible and (search == "iterative" or winner is None or row["dev_cand"] > winner["dev_cand"]):
            winner = row
    selected = winner["round"] if winner else None
    if selected != run["selected_round"] or (winner and winner["candidate_hash"] != run["source_hash"]):
        raise ValueError(f"{tag}: recorded nominee differs from the replayed selection")
    finalist = artifacts / "outbox" / f"{tag}_final.py"
    if hashlib.sha256(finalist.read_bytes()).hexdigest() != run["sha256"]:
        raise ValueError(f"{tag}: final source differs from the locked snapshot")
    sealed_gain = round(100 * (run["sealed_success"] - baseline) / n_seeds)
    dev_gain = round(100 * (run["dev_final"] - run["dev_initial"]))
    if (sealed_gain, dev_gain, sealed_gain - dev_gain) != (
            run["sealed_gain_pp"], run["dev_gain_pp"], run["gap_pp"]):
        raise ValueError(f"{tag}: gain calculations do not match the stored scores")


def summarize(artifacts):
    scores = json.loads((artifacts / "sealed_results.json").read_text())
    n_seeds = scores["n_seeds"]
    model = scores["model"]
    lines = [
        "# v3 matched-budget results",
        "",
        f"All candidates were generated with `{model}`. "
        f"CaPV0 scored {scores['baseline_success']}/{n_seeds} on the new holdout.",
        "Gains compare each finalist with CaPV0 on the same split.",
        "",
        "| Procedure | Run | Selected round | Dev gain (pp) | Holdout success | "
        "Holdout gain (pp) | Gain gap (pp) |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    gains = {search: [] for search in LABELS}
    cost_rows = []
    resumes = []
    for tag, run in scores["runs"].items():
        _, search, repeat = tag.split("_")
        selected = run["selected_round"] if run["selected_round"] is not None else "baseline"
        gained = run["sealed_gain_pp"]
        lines.append(f"| {LABELS[search]} | {repeat} | {selected} | {run['dev_gain_pp']:+} "
                     f"| {run['sealed_success']}/{n_seeds} | {gained:+} | {run['gap_pp']:+} |")
        gains[search].append(gained)
        trace = artifacts / "runs" / tag / "trace.jsonl"
        rows = [json.loads(row) for row in trace.read_text().splitlines()]
        verify_run(artifacts, tag, run, rows, scores["baseline_success"], n_seeds)
        status = Counter(row["status"] for row in rows)
        resume = run.get("resume")
        if resume:
            resumes.append(f"- {tag} reused {resume['prefix_rounds']} rounds and "
                           f"retained {resume['billing_rejections']} billing rejections in the original log.")
        usage = run["usage"]
        cost = cost_bounds(rows, model)
        estimate = f"${cost[0]:.2f}–${cost[1]:.2f}" if cost is not None else "—"
        cost_rows.append(
            f"| {tag} | {len(rows)} | {status['evaluated']} | {run['noop']} | "
            f"{status['duplicate']} | {status['build_failed']} | {status['proposal_failed']} | "
            f"{usage.get('prompt_tokens', '—')} | {usage.get('completion_tokens', '—')} | "
            f"{run['usage_reported_rounds']} | {run['wall_seconds'] / 60:.1f} | {estimate} |")
    lines += ["", "Each procedure has two independent model runs.", ""]
    for search, values in gains.items():
        lines.append(f"- **{LABELS[search]}** averaged {mean(values):+.1f} pp "
                     f"with a range of {min(values):+} to {max(values):+} pp.")
    lines += [
        "",
        "Offline verification replayed the C4 decisions and checked the four finalist hashes.",
        "",
        "## Budget and failure counts",
        "",
        "| Run | Requests | Full dev evals | Zero flips | Duplicate | Invalid | API error | "
        "Input tokens | Output tokens | Token records | Minutes | Estimated cost |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        *cost_rows,
        "",
        "Token totals cover responses that reported usage. Output tokens include reasoning "
        "where reported by the provider.",
        f"Cost ranges apply the off-peak and peak rates for `{model}` to reported tokens. [DeepSeek rate card]({PRICING})",
        "",
    ]
    if resumes:
        lines += [
            "## Provider billing interruption",
            "",
            "Billing rejections generated no candidate. The completed prefixes were replayed "
            "before resuming with the same settings. Minutes in the table cover the continuation; "
            "token totals include the preserved prefixes.",
            "",
            *resumes,
            "",
        ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifacts", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    result = summarize(args.artifacts)
    if args.out:
        args.out.write_text(result, encoding="utf-8")
    else:
        print(result)


if __name__ == "__main__":
    main()
