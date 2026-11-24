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
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
import time

import accept
import attribute
import config
import evalx
import make_policy
import policy_worker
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
    ap.add_argument("--search", default="iterative", choices=["iterative", "independent"])
    ap.add_argument("--matched-budget", action="store_true",
                    help="每轮只提交一次模型请求，失败计入预算")
    ap.add_argument("--isolate-policies", action="store_true",
                    help="在禁止联网的 macOS 子进程内运行生成的候选策略")
    ap.add_argument("--resume-from", type=Path,
                    help="从余额中断的旧运行恢复未被计费拒绝前的连续轨迹")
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
    if args.rounds < 1:
        ap.error("--rounds 须大于 0")
    if args.proposer == "http" and not config.API_KEY:
        ap.error("未设置 RSI_API_KEY")
    if args.resume_from and not (args.matched_budget and args.isolate_policies
                                 and args.proposer == "http"):
        ap.error("--resume-from 需要隔离的匹配预算 HTTP 运行")
    if args.isolate_policies:
        policy_worker.execute({"action": "probe"}, config.ARTIFACTS)

    tag = args.tag or f"{args.gate}_{args.proposer}_{int(time.time())}"
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", tag):
        ap.error("--tag 只能包含字母、数字、连字符和下划线")
    run_dir = os.path.join(config.RUNS, tag)
    try:
        os.makedirs(run_dir)
    except FileExistsError:
        ap.error(f"运行标签已存在: {tag}")
    os.makedirs(config.OUTBOX, exist_ok=True)
    trace_path = os.path.join(run_dir, "trace.jsonl")

    if not args.quiet:
        sealed.banner()
        print(f"run={tag}  gate={args.gate}  split={args.split}  "
              f"noise={args.noise}  proposer={args.proposer}  base={args.base}")

    policy, src = load_base(args.base)
    base_hash = make_policy.source_hash(src)
    initial_hash = base_hash
    t0 = time.time()
    started = time.monotonic()
    records = sealed.evaluate_dev(policy, split=args.split, noise=args.noise)
    vec = evalx.success_vector(records)
    base_rate = sum(vec) / len(vec)
    initial_dev_rate = base_rate
    if not args.quiet:
        print(f"\n[round 0] {args.base}  dev{args.split} = {base_rate:.0%}  "
              f"({sum(vec)}/{len(vec)}, {time.time() - t0:.0f}s)")

    rejected, tried = [], set()
    accepted_count = 0
    trace = []
    independent = args.search == "independent"
    fixed_prompt = None
    best = None
    selected_round = None

    resume_info = None
    if args.resume_from:
        trace, resume_info = recover_prefix(args, Path(run_dir), tag, initial_hash, vec)
        evaluated = [row for row in trace if row["status"] == "evaluated"]
        tried = {row["candidate_hash"] for row in evaluated}
        if independent:
            best = max((row for row in evaluated if row.get("eligible")),
                       key=lambda row: row["dev_cand"], default=None)
        else:
            accepted = [row for row in evaluated if row.get("accepted")]
            accepted_count = len(accepted)
            if accepted:
                last = accepted[-1]
                src, vec, base_hash = last["candidate_src"], last["vec_cand"], last["candidate_hash"]
                base_rate, selected_round = last["dev_cand"], last["round"]
                restored = policy_worker.execute(
                    dict(action="evaluate", response=src, base_src=src, tried=[],
                         max_diff=0, smoke_seeds=[], seeds=sealed.dev_seeds(args.split),
                         noise=args.noise), run_dir)
                if (restored["status"] != "evaluated"
                        or evalx.success_vector(restored["records"]) != vec):
                    raise RuntimeError("恢复后的保留策略与原轨迹成败向量不一致")
                records = restored["records"]
            for row in trace:
                if row["status"] == "evaluated" and not row["accepted"]:
                    rejected.append(dict(round=row["round"], reason=row["reason"],
                                         dev_cand=row["dev_cand"]))
                elif row["status"] == "build_failed" and "超过上限" in row.get("error", ""):
                    rejected.append(dict(round=row["round"], reason=f"改动过大: {row['error']}",
                                         dev_cand=None))

    for r in range(len(trace) + 1, args.rounds + 1):
        attr_text = attribute.report(records)
        prompt = fixed_prompt or propose.build_prompt(
            src, attr_text, [] if independent else rejected, r,
            steps=config.MAX_STEPS, noise=args.noise, max_diff=args.max_diff)
        if independent:
            fixed_prompt = prompt
        with open(os.path.join(run_dir, f"prompt_r{r:02d}.md"), "w") as f:
            f.write(prompt)

        usage = {}
        entry = dict(round=r, attribution=attr_text, prompt_file=f"prompt_r{r:02d}.md",
                     base_rate=base_rate, base_hash=base_hash,
                     usage=usage, api_calls=1 if args.proposer == "http" and args.matched_budget else None)
        try:
            resp = propose.propose(args.proposer, prompt, r - 1,
                                   raw_path=os.path.join(run_dir, f"raw_r{r:02d}.txt"),
                                   single_call=args.matched_budget, usage=usage)
        except propose.InsufficientBalance as e:
            entry.update(status="proposal_failed", error=str(e), error_code=402)
            trace.append(entry)
            _append(trace_path, entry)
            print(f"[round {r}] {e}", file=sys.stderr)
            break
        except Exception as e:
            print(f"[round {r}] 提议失败: {e}")
            if args.matched_budget:
                entry.update(status="proposal_failed", error=str(e))
                trace.append(entry)
                _append(trace_path, entry)
                continue
            break
        if resp is None:
            print(f"[round {r}] 候选池已空, 结束")
            break

        smoke_seeds = sealed.dev_seeds(args.split)[:args.smoke_n]
        t0 = time.time()
        isolated_records = None
        try:
            name = f"{tag}_r{r:02d}"
            if args.isolate_policies:
                result = policy_worker.execute(
                    dict(action="evaluate", response=resp, base_src=src, tried=sorted(tried),
                         max_diff=args.max_diff, smoke_seeds=smoke_seeds,
                         seeds=sealed.dev_seeds(args.split), noise=args.noise), run_dir)
                if result["status"] == "build_failed":
                    raise make_policy.CandidateError(result["error"], result["diff"])
                cand = result["candidate"]
                cand["path"] = os.path.join(config.OUTBOX, f"{name}.py")
                with open(cand["path"], "w", encoding="utf-8") as f:
                    f.write(cand["src"])
                isolated_records = result.get("records")
            else:
                cand = make_policy.build(resp, name, smoke_seeds,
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

        if isolated_records is None:
            t0 = time.time()
            isolated_records = sealed.evaluate_dev(cand["factory"](), split=args.split, noise=args.noise)
        cand_records = isolated_records
        cand_vec = evalx.success_vector(cand_records)
        dt = time.time() - t0

        ok, info = accept.decide(args.gate, vec, cand_vec)
        entry.update(status="evaluated", dev_prev=info["rate_prev"],
                     dev_cand=info["rate_cand"], improved=info["improved"],
                     regressed=info["regressed"], p_value=info.get("p_value"),
                     decision=info["decision"], reason=info["reason"],
                     accepted=bool(ok and not independent), eligible=bool(ok), seconds=round(dt, 1),
                     vec_prev=vec, vec_cand=cand_vec,
                     clusters=attribute.clusters_of(cand_records))

        if independent:
            if ok and (best is None or info["rate_cand"] > best["dev_cand"]):
                best = entry
            mark = "eligible" if ok else "ineligible"
        elif ok:
            src, vec, records = cand["src"], cand_vec, cand_records
            base_rate = info["rate_cand"]
            base_hash = cand["hash"]
            accepted_count += 1
            selected_round = r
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

    if best is not None:
        src = best["candidate_src"]
        base_rate = best["dev_cand"]
        base_hash = best["candidate_hash"]
        selected_round = best["round"]
        accepted_count = 1

    summary = dict(tag=tag, gate=args.gate, split=args.split, noise=args.noise,
                   proposer=args.proposer, base=args.base, rounds=len(trace),
                   search=args.search, rounds_requested=args.rounds,
                   matched_budget=args.matched_budget,
                   isolated_policies=args.isolate_policies,
                   model=config.MODEL if args.proposer == "http" else None,
                   temperature=config.TEMPERATURE if args.proposer == "http" else None,
                   thinking="enabled" if args.proposer == "http" and args.matched_budget else None,
                   reasoning_effort="high" if args.proposer == "http" and args.matched_budget else None,
                   max_tokens=config.MAX_TOKENS if args.proposer == "http" else None,
                   smoke_n=args.smoke_n,
                   api_calls=sum(e["api_calls"] or 0 for e in trace) if args.matched_budget else None,
                   usage={key: sum(e["usage"].get(key, 0) or 0 for e in trace)
                          for key in ("prompt_tokens", "completion_tokens", "total_tokens")
                          if any(key in e["usage"] for e in trace)},
                   usage_reported_rounds=sum(bool(e["usage"]) for e in trace),
                   wall_seconds=round(time.monotonic() - started, 1),
                   evaluated=sum(e["status"] == "evaluated" for e in trace),
                   initial_dev_rate=initial_dev_rate,
                   initial_policy_hash=initial_hash, final_policy_hash=base_hash,
                   selected_round=selected_round,
                   resume=resume_info,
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
    if any(propose.billing_rejection(row) for row in trace):
        raise SystemExit(2)


def _append(path, entry):
    with open(path, "a") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def recover_prefix(args, run_dir, tag, initial_hash, initial_vec):
    previous = args.resume_from
    summary = json.loads((previous / "summary.json").read_text())
    expected = dict(tag=tag, gate=args.gate, search=args.search, split=args.split,
                    noise=args.noise, base=args.base, rounds_requested=args.rounds,
                    proposer=args.proposer, matched_budget=True, isolated_policies=True,
                    max_diff=args.max_diff, smoke_n=args.smoke_n, model=config.MODEL,
                    temperature=config.TEMPERATURE, max_tokens=config.MAX_TOKENS,
                    thinking="enabled", reasoning_effort="high",
                    dev_hash=sealed.DEV_HASH[args.split], initial_policy_hash=initial_hash)
    for key, value in expected.items():
        if summary.get(key) != value:
            raise ValueError(f"{tag}: cannot resume with a different {key}")
    original = (previous / "trace.jsonl").read_bytes()
    rows = [json.loads(line) for line in original.splitlines()]
    if len(rows) > args.rounds or [row["round"] for row in rows] != list(range(1, len(rows) + 1)):
        raise ValueError(f"{tag}: the original trace must have contiguous rounds")
    boundary = next((i for i, row in enumerate(rows) if propose.billing_rejection(row)), len(rows))
    suffix = rows[boundary:]
    if ((not suffix and len(rows) != args.rounds)
            or not all(propose.billing_rejection(row) for row in suffix)):
        raise ValueError(f"{tag}: the run lacks an uninterrupted billing-rejection suffix")
    prefix = rows[:boundary]
    first_eval = next((row for row in prefix if row["status"] == "evaluated"), None)
    if first_eval and first_eval["vec_prev"] != initial_vec:
        raise ValueError(f"{tag}: the development baseline no longer replays exactly")
    for row in prefix:
        r = row["round"]
        for pattern in (f"prompt_r{r:02d}.md", f"raw_r{r:02d}.txt.*"):
            for path in previous.glob(pattern):
                shutil.copyfile(path, run_dir / path.name)
        if "candidate_src" in row:
            if make_policy.source_hash(row["candidate_src"]) != row["candidate_hash"]:
                raise ValueError(f"{tag}: prior candidate hash differs in round {r}")
            path = Path(config.OUTBOX) / f"{tag}_r{r:02d}.py"
            path.write_text(row["candidate_src"], encoding="utf-8")
            row["candidate_file"] = str(path)
        _append(run_dir / "trace.jsonl", row)
    return prefix, dict(prior_trace_sha256=hashlib.sha256(original).hexdigest(),
                        prefix_rounds=len(prefix), billing_rejections=len(suffix),
                        prior_wall_seconds=summary.get("wall_seconds"))


if __name__ == "__main__":
    main()
