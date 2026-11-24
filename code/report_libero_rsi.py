"""Generate an auditable table for the completed two-task LIBERO comparison."""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

from libero_compare import compare, read_json
from libero_rsi import Experiment, METHODS, REPEATS, TASKS


def trace_stats(directory, rounds):
    rows = [read_json(directory / f"round-{index:02}" / "decision.json")
            for index in range(1, rounds + 1)]
    tokens = sum((row.get("usage") or {}).get("total_tokens", 0) for row in rows)
    models = Counter(row["model"] for row in rows if row.get("model"))
    return (
        sum("result" in row for row in rows),
        sum(row["accepted"] for row in rows),
        tokens,
        models,
    )


def completed_path(exp, slot, task, split, params):
    marked = read_json(slot / "completed.json")
    if marked["params"] != params or marked["split"] != split:
        raise ValueError(f"Completed score uses a different configuration: {slot}")
    result = slot / marked["attempt"] / "result"
    exp.check_result(result, task, split)
    return result


def report(exp, split):
    frozen = exp.frozen()
    locked = read_json(exp.out / "finalists.json")
    if exp.finalist_content() != locked:
        raise ValueError("Finalist manifest disagrees with completed trajectories")
    records = exp.out / split
    exported = read_json(records / "scores.json")
    models = Counter()
    table = []
    for task in TASKS:
        configs = locked["parameters"][task]
        base = completed_path(exp, records / task / "baseline", task, split, configs["baseline"])
        table.append((task, base, configs))
    lines = ["# LIBERO 双任务 RSI 结果", "",
             f"留出切分为 `{split}`。每个任务独立比较，以标准步数内成功为主指标。", ""]
    for task, base, configs in table:
        horizon = {"spatial_t0": 220, "goal_t0": 300}[task]
        lines += [f"## {task}（{horizon} 步）", "",
                  "| 版本 | 成功数 | 相对基线改进 / 退步 | 有效候选 / 请求 | 通过 C4 | Token |",
                  "| --- | ---: | ---: | ---: | ---: | ---: |"]
        scores = {method: [] for method in METHODS}
        for label, params in configs.items():
            current = completed_path(exp, records / task / label, task, split, params)
            result = compare(exp.benchmark, base, current, task=task)["overall"]["success_1_0x"]
            observed = {name: result[name] for name in ("episodes", "candidate_successes", "improved", "regressed")}
            if exported[task][label] != observed:
                raise ValueError(f"Exported result disagrees with rollouts: {task}/{label}")
            n, wins = result["episodes"], result["candidate_successes"]
            delta = f"{result['improved']} / {result['regressed']}"
            if label == "baseline":
                lines.append(f"| 起始策略 | {wins}/{n} | — | — | — | — |")
                continue
            method, repeat = label.rsplit("-", 1)
            directory = exp.out / "trajectories" / task / method / repeat
            count, accepted, tokens, observed_models = trace_stats(directory, frozen["rounds"])
            models.update(observed_models)
            scores[method].append(100 * wins / n)
            lines.append(f"| {label} | {wins}/{n} | {delta} | {count}/{frozen['rounds']} | {accepted} | {tokens:,} |")
        c4 = sum(scores["c4"]) / len(REPEATS)
        independent = sum(scores["independent"]) / len(REPEATS)
        lines += ["", f"两次重复均值为 C4 {c4:g}%，独立采样 {independent:g}%，差值 {c4-independent:+g} 个百分点。", ""]
    budget = exp.budget()
    reserved = sum(row["episodes"] for row in budget["reservations"])
    lines += ["## 预算和解释范围", "",
              f"计划为每条轨迹 {frozen['rounds']} 次请求。开发回合预算记账包含此前的 {budget['prior_episodes']} 个回合与本轮预留的 {reserved} 个回合。",
              "预留数包含启动后中断的评测。表中的通过 C4 数量指独立采样的合格候选数或迭代中实际采纳数。",
              "每组只有两次重复，结论按任务描述。", ""]
    if models:
        lines.append("API 返回模型标识及应答数：" + "、".join(f"`{model}` {count}" for model, count in models.items()) + "。")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", type=Path, required=True)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--split", choices=("sealed_id", "sealed_ood"), default="sealed_id")
    args = parser.parse_args()
    print(report(Experiment(args.benchmark, args.run), args.split), end="")


if __name__ == "__main__":
    main()
