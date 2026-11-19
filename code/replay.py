"""离线重放: 用同一份 trace 评估任意接受策略、做置换校准、算功效.

全部 0 次 API / 0 次仿真 —— 这是把"阈值扫描"从 3 遍闭环变成 0 遍的关键.

⚠️ 限制（必须写进报告 Limitations）:
重放假设候选序列固定。真闭环里"被拒"会改变后续上下文, 所以重放路径在
第一次拒绝之后与真闭环分叉。因此重放只用于**敏感性分析与校准**,
主结果必须来自真闭环 (loop.py 直接产出的 summary.json)。
"""
import argparse
import json
import os

import accept
import config
import stats


def load_trace(run_dir):
    path = os.path.join(run_dir, "trace.jsonl")
    rows = []
    with open(path) as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return [r for r in rows if r.get("status") == "evaluated"]


def replay_chain(rows, gate):
    """沿记录下来的候选序列走一遍, 返回最终 dev 率与决定序列."""
    cur = rows[0]["vec_prev"] if rows else []
    rate = sum(cur) / len(cur) if cur else 0.0
    decisions = []
    for r in rows:
        ok, info = accept.GATES[gate](r["vec_prev"], r["vec_cand"])
        decisions.append(dict(round=r["round"], accepted=ok,
                              rate=info["rate_cand"], p=info.get("p_value")))
        if ok:
            cur = r["vec_cand"]
            rate = info["rate_cand"]
    return rate, decisions


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, help="runs/<tag>")
    ap.add_argument("--perm", type=int, default=1000)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    run_dir = args.run if os.path.isdir(args.run) else os.path.join(config.RUNS, args.run)
    rows = load_trace(run_dir)
    if not rows:
        raise SystemExit("trace 里没有可重放的轮次")

    print(f"\n重放 {len(rows)} 轮  ({os.path.basename(run_dir)})")
    print(f"{'门控':<14}{'接受':>6}{'最终dev':>10}   决定序列")
    print("-" * 74)
    result = {}
    for g in accept.GATES:
        rate, dec = replay_chain(rows, g)
        seq = "".join("+" if d["accepted"] else "." for d in dec)
        print(f"{g:<14}{sum(d['accepted'] for d in dec):>6}{rate:>9.0%}   {seq}")
        result[g] = dict(final_dev_rate=rate,
                         accepted=sum(d["accepted"] for d in dec),
                         decisions=dec)

    print("\n门控尺寸（H0: 候选与基线一样好。理论上 McNemar 应 ≈ 2.5%）")
    print(f"{'门控':<14}{'接受率':>10}")
    print("-" * 30)
    calib = {}
    for g in accept.GATES:
        fn = accept.GATES[g]
        calib[g] = stats.null_accept_rate(fn, n=100, discordant_rate=0.25,
                                         n_iter=args.perm)
        print(f"{g:<14}{calib[g]:>9.1%}")

    print("\n功效: 给定不一致率与真实提升, 门控接受的概率（n=100）")
    print(f"{'不一致率':>8}{'真实提升':>10}{'a=.05':>9}{'a=.20':>9}")
    print("-" * 40)
    for row in stats.power_table(100, n_sim=300):
        print(f"{row['discordant']:>8.2f}{row['advantage']:>10.2f}"
              f"{row['power_a0.05']:>9.2f}{row['power_a0.2']:>9.2f}")

    out = args.out or os.path.join(run_dir, "replay.json")
    with open(out, "w") as f:
        json.dump(dict(replay=result, null_accept_rate=calib,
                       approximate=True,
                       caveat="重放假设候选序列固定; 首次拒绝后路径会与真闭环分叉"),
                  f, indent=2, ensure_ascii=False)
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()
