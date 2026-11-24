"""密封集一次性批量评分 —— 全流程唯一允许读 sealed 的地方.

为什么是"一次性批量": 如果每接受一个补丁就去 sealed 上看一眼, 密封集就成了第二个
dev 集, 整个设计立刻失效. 所以协议是: 循环里只看 dev; 循环全部结束后, 把所有 run
里出现过的候选**一次性**评一遍 —— 一个进程、一次读取、留一条日志.

用法:  SEALED_UNLOCK=1 python final_eval.py --runs smoke_c3 smoke_c4
"""
import argparse
import json
import os
import sys

import accept
import config
import make_policy
import sealed


def load_run(path):
    run_dir = path if os.path.isdir(path) else os.path.join(config.RUNS, path)
    with open(os.path.join(run_dir, "summary.json")) as f:
        summary = json.load(f)
    rows = []
    with open(os.path.join(run_dir, "trace.jsonl")) as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return run_dir, summary, [r for r in rows if r.get("status") == "evaluated"]


def reads_for(sealed_hash):
    """这个密封集被读过几次. 按哈希分辨, 因为换切分后旧日志依然在."""
    if not os.path.exists(sealed.SEALED_LOG):
        return 0
    n = 0
    with open(sealed.SEALED_LOG) as f:
        for line in f:
            try:
                if json.loads(line).get("sealed_hash") == sealed_hash:
                    n += 1
            except Exception:
                continue
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    if reads_for(sealed.SEALED_HASH) and not args.force:
        print(f"⚠️  当前密封集 (sha256 {sealed.SEALED_HASH[:12]}…) 已被读过 "
              f"{reads_for(sealed.SEALED_HASH)} 次.")
        print("   再读一次会破坏'只读一次'的承诺, 并让 sealed 实质变成第二个 dev 集.")
        print("   确认要重跑(例如冒烟阶段)请加 --force, 日志会如实记录.")
        sys.exit(1)

    sealed.banner()
    import cap_policies

    loaded = []
    factories = {}
    for p in args.runs:
        run_dir, summary, rows = load_run(p)
        if summary.get("matched_budget") or summary.get("search") == "independent":
            ap.error("v3 实验请先锁定最终策略，再通过 experiment_v3.py score 评分")
        base_cls = summary["base"]
        base_hash = make_policy.source_hash(make_policy.base_source(base_cls))
        if base_hash not in factories:
            factories[base_hash] = (lambda c=getattr(cap_policies, base_cls): c())
        for r in rows:
            h = r["candidate_hash"]
            if h not in factories:
                with open(r["candidate_file"]) as f:
                    factories[h] = make_policy.load_source(f.read(), f"sealed_{h}")[0]
        loaded.append((run_dir, summary, rows, base_hash))

    print(f"一次性评分 {len(factories)} 个策略 x {len(config.SEALED_SEEDS)} 回合 "
          f"≈ {len(factories) * 11}s")
    scores = sealed.read_sealed(factories, force=args.force)

    print(f"\n{'hash':<14}{'sealed':>9}{'95% CI':>16}")
    print("-" * 42)
    for h, s in sorted(scores.items(), key=lambda kv: -kv[1]["success_rate"]):
        print(f"{h:<14}{s['success_rate']:>8.0%}   [{s['ci'][0]:.2f},{s['ci'][1]:.2f}]")

    for run_dir, summary, rows, base_hash in loaded:
        for r in rows:
            sc = scores[r["candidate_hash"]]["success_rate"]
            sb = scores[r["base_hash"]]["success_rate"]
            r.update(sealed_cand=sc, sealed_base=sb,
                     sealed_delta=round(sc - sb, 4),
                     change_label=accept.label_change(0.0, sc - sb, tol=0.01))

        out = dict(sealed_hash=sealed.SEALED_HASH, n_seeds=len(config.SEALED_SEEDS),
                   split_version=config.SPLIT_VERSION,
                   run=summary["tag"], gate=summary["gate"],
                   scores={k: {kk: vv for kk, vv in v.items() if kk != "vector"}
                           for k, v in scores.items()},
                   rounds=[{k: r.get(k) for k in
                            ("round", "candidate_hash", "base_hash", "accepted",
                             "dev_prev", "dev_cand", "sealed_base", "sealed_cand",
                             "sealed_delta", "change_label")} for r in rows])
        with open(os.path.join(run_dir, "sealed_scores.json"), "w") as f:
            json.dump(out, f, indent=2, ensure_ascii=False)

        print(f"\n[{summary['tag']}]  {summary['gate']}")
        print(f"{'轮':>3}{'接受':>6}{'devΔ':>8}{'sealedΔ':>10}   标注")
        print("-" * 44)
        for r in out["rounds"]:
            print(f"{r['round']:>3}{'Y' if r['accepted'] else '.':>6}"
                  f"{r['dev_cand'] - r['dev_prev']:>+8.0%}{r['sealed_delta']:>+10.0%}"
                  f"   {r['change_label']}")

        acc = [r for r in out["rounds"] if r["accepted"]]
        harm = [r for r in acc if r["change_label"] == "harmful"]
        retained = out["rounds"][0]["base_hash"]
        for r in out["rounds"]:
            if r["accepted"]:
                retained = r["candidate_hash"]
        if acc:
            print(f"被接受 {len(acc)} 个, 其中实际有害 {len(harm)} 个 "
                  f"({len(harm) / len(acc):.0%})")
        print(f"最终保留版本 {retained} 的 sealed 分: "
              f"{scores[retained]['success_rate']:.0%}   "
              f"（该 run 内最高候选 {max(s['success_rate'] for h, s in scores.items() if h in {r['candidate_hash'] for r in out['rounds']}):.0%}）")


if __name__ == "__main__":
    main()
