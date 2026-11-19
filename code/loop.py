"""RSI 闭环: 评测 -> 归因 -> 提议 -> 冒烟 -> 评测 -> 门控 -> 接受/回滚.

用法
----
python loop.py --proposer stub --gate C4 --rounds 8 --tag smoke_c4
python loop.py --proposer http --gate C3 --rounds 30 --tag run_c3

产出 runs/<tag>/
  trace.jsonl     每轮一行: 候选、配对计数、门控决定、归因原文、prompt
  summary.json    最终状态
  outbox/<tag>_rNN.py  每个候选策略的源码（可复现、可批量密封评分）
"""
import argparse
import json
import os
import time

import accept
import attribute
import config
import evalx
import make_policy
import propose
import sealed


def load_base(name):
    import cap_policies
    if not hasattr(cap_policies, name):
        raise SystemExit(f"cap_policies 里没有 {name}")
    return getattr(cap_policies, name)(), make_policy.base_source(name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gate", default="C4", choices=list(accept.GATES))
    ap.add_argument("--rounds", type=int, default=6)
    ap.add_argument("--split", default="A", choices=list(config.DEV_SPLITS))
    ap.add_argument("--noise", type=float, default=config.OBS_NOISE)
    ap.add_argument("--proposer", default="stub", choices=["stub", "http"])
    ap.add_argument("--base", default="CaPV0")
    ap.add_argument("--tag", default=None)
    ap.add_argument("--smoke-n", type=int, default=3)
    ap.add_argument("--max-diff", type=int, default=config.MAX_DIFF_LINES,
                    help="改动行数上限, 超过即判不合格 (0=不设限)")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    tag = args.tag or f"{args.gate}_{args.proposer}_{int(time.time())}"
    run_dir = os.path.join(config.RUNS, tag)
    os.makedirs(run_dir, exist_ok=True)
    os.makedirs(config.OUTBOX, exist_ok=True)
    trace_path = os.path.join(run_dir, "trace.jsonl")

    if not args.quiet:
        sealed.banner()
        print(f"run={tag}  gate={args.gate}  split={args.split}  "
              f"noise={args.noise}  proposer={args.proposer}  base={args.base}")

    policy, src = load_base(args.base)
    base_hash = make_policy.source_hash(src)
    t0 = time.time()
    records = sealed.evaluate_dev(policy, split=args.split, noise=args.noise)
    vec = evalx.success_vector(records)
    base_rate = sum(vec) / len(vec)
    if not args.quiet:
        print(f"\n[round 0] {args.base}  dev{args.split} = {base_rate:.0%}  "
              f"({sum(vec)}/{len(vec)}, {time.time() - t0:.0f}s)")

    rejected, tried = [], set()
    accepted_count = 0
    trace = []

    for r in range(1, args.rounds + 1):
        attr_text = attribute.report(records)
        prompt = propose.build_prompt(src, attr_text, rejected, r,
                                      steps=config.MAX_STEPS, noise=args.noise,
                                      max_diff=args.max_diff)
        with open(os.path.join(run_dir, f"prompt_r{r:02d}.md"), "w") as f:
            f.write(prompt)

        try:
            resp = propose.propose(args.proposer, prompt, r - 1,
                                   raw_path=os.path.join(run_dir, f"raw_r{r:02d}.txt"))
        except Exception as e:
            print(f"[round {r}] 提议失败: {e}")
            break
        if resp is None:
            print(f"[round {r}] 候选池已空, 结束")
            break

        entry = dict(round=r, attribution=attr_text, prompt_file=f"prompt_r{r:02d}.md",
                     base_rate=base_rate, base_hash=base_hash)

        smoke_seeds = sealed.dev_seeds(args.split)[:args.smoke_n]
        try:
            cand = make_policy.build(resp, f"{tag}_r{r:02d}", smoke_seeds,
                                    base_src=src, max_diff=args.max_diff)
        except make_policy.CandidateError as e:
            entry.update(status="build_failed", error=str(e), diff=e.diff)
            trace.append(entry)
            _append(trace_path, entry)
            print(f"[round {r}] 候选不可用: {e}")
            if "超过上限" in str(e):
                # 让模型下一轮知道"大了", 否则它会一直交重写版
                rejected.append(dict(round=r, reason=f"改动过大: {e}",
                                     dev_cand=None))
            continue

        entry.update(candidate_hash=cand["hash"], candidate_file=cand["path"],
                     candidate_src=cand["src"], diff=cand.get("diff"))
        if cand["hash"] in tried:
            entry.update(status="duplicate")
            trace.append(entry)
            _append(trace_path, entry)
            print(f"[round {r}] 与之前候选重复, 跳过")
            continue
        tried.add(cand["hash"])

        t0 = time.time()
        cand_records = sealed.evaluate_dev(cand["factory"](), split=args.split, noise=args.noise)
        cand_vec = evalx.success_vector(cand_records)
        dt = time.time() - t0

        ok, info = accept.decide(args.gate, vec, cand_vec)
        entry.update(status="evaluated", dev_prev=info["rate_prev"],
                     dev_cand=info["rate_cand"], improved=info["improved"],
                     regressed=info["regressed"], p_value=info.get("p_value"),
                     decision=info["decision"], reason=info["reason"],
                     accepted=bool(ok), seconds=round(dt, 1),
                     vec_prev=vec, vec_cand=cand_vec,
                     clusters=attribute.clusters_of(cand_records))

        if ok:
            policy, src, vec, records = cand["factory"](), cand["src"], cand_vec, cand_records
            base_rate = info["rate_cand"]
            base_hash = cand["hash"]
            accepted_count += 1
            mark = "ACCEPT"
        else:
            rejected.append(dict(round=r, reason=info["reason"],
                                 dev_cand=info["rate_cand"]))
            mark = "reject"

        trace.append(entry)
        _append(trace_path, entry)
        print(f"[round {r}] dev {info['rate_prev']:.0%} -> {info['rate_cand']:.0%} "
              f"(+{info['improved']}/-{info['regressed']}, p={info.get('p_value', 1):.3f}) "
              f"{mark}  {cand['hash']}  {dt:.0f}s")

    summary = dict(tag=tag, gate=args.gate, split=args.split, noise=args.noise,
                   proposer=args.proposer, base=args.base, rounds=len(trace),
                   accepted=accepted_count,
                   max_diff=args.max_diff,
                   split_version=config.SPLIT_VERSION,
                   rejected_too_large=sum(1 for e in trace
                                          if "超过上限" in (e.get("error") or "")),
                   noop=sum(1 for e in trace if e.get("status") == "evaluated"
                            and e.get("improved", 0) + e.get("regressed", 0) == 0),
                   final_dev_rate=base_rate,
                   final_policy_file=os.path.join(config.OUTBOX, f"{tag}_final.py"),
                   sealed_hash=sealed.SEALED_HASH,
                   dev_hash=sealed.DEV_HASH[args.split])
    with open(summary["final_policy_file"], "w") as f:
        f.write(src)
    with open(os.path.join(run_dir, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print(f"\n最终 dev{args.split} = {base_rate:.0%}, 接受 {accepted_count}/{len(trace)} 次改动")
    print(f"trace -> {trace_path}")


def _append(path, entry):
    with open(path, "a") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
