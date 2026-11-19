"""从一条轨迹里挑出"有说服力"的回合并录像.

两种回合最值得看:
  gained —— 改动前失败、改动后成功 (这一改真的有用)
  lost   —— 改动前成功、改动后失败 (这一改其实有害, 但被门控放过了)

用法
----
# 指定轮次: 把第 6 轮的 gained/lost 各录一条
python highlights.py --run v2_c4 --round 6

# 自动挑: 按 dev 变化幅度取最猛的两轮
python highlights.py --run v2_c3 --auto 2

# 只录 gained
python highlights.py --run v2_c4 --round 6 --kinds gained
"""
import argparse
import json
import os

import config
import make_policy
import record

BASE = "CaPV0"


def load_rows(tag):
    p = os.path.join(config.RUNS, tag, "trace.jsonl")
    rows = [json.loads(l) for l in open(p) if l.strip()]
    return [r for r in rows if r.get("status") == "evaluated"]


def retained_before(tag, rows, rnd):
    """第 rnd 轮开始前保留的那版源码 (用于 before/after 对比)."""
    src = make_policy.base_source(BASE)
    for row in sorted(rows, key=lambda x: x["round"]):
        if row["round"] < rnd and row.get("accepted"):
            src = row["candidate_src"]
    path = os.path.join(config.OUTBOX, f"_retained_{tag}_r{rnd:02d}.py")
    with open(path, "w") as f:
        f.write(src)
    return path


def flips(row, kind):
    """gained: 改动前失败、改动后成功; lost: 改动前成功、改动后失败.

    注意别写成 (cand - prev) == 0 —— 那会选中"改动前后一样"的回合,
    结果录出来的"变差"片段里策略其实是成功的(踩过一次).
    """
    prev, cand = row["vec_prev"], row["vec_cand"]
    if kind == "gained":
        return [i for i, (a, b) in enumerate(zip(prev, cand)) if a == 0 and b == 1]
    return [i for i, (a, b) in enumerate(zip(prev, cand)) if a == 1 and b == 0]


def run_split(tag):
    p = os.path.join(config.RUNS, tag, "summary.json")
    try:
        return json.load(open(p)).get("split", "A")
    except Exception:
        return "A"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--round", type=int, action="append", default=None)
    ap.add_argument("--auto", type=int, default=0,
                    help="自动挑 N 轮 (按 |dev 变化| 排序, 取被接受的)")
    ap.add_argument("--kinds", default="gained,lost")
    ap.add_argument("--max", type=int, default=1, help="每种每个轮次录几条")
    ap.add_argument("--size", default="480x360")
    ap.add_argument("--fps", type=int, default=20)
    ap.add_argument("--noise", type=float, default=config.OBS_NOISE)
    ap.add_argument("--outroot", default=os.path.join(config.RUNS, "media"))
    a = ap.parse_args()

    rows = load_rows(a.run)
    by_round = {r["round"]: r for r in rows}
    picks = list(a.round or [])
    if a.auto:
        acc = sorted([r for r in rows if r.get("accepted")],
                     key=lambda r: -abs(r["dev_cand"] - r["dev_prev"]))
        picks += [r["round"] for r in acc[:a.auto]]
    if not picks:
        picks = [rows[-1]["round"]]

    kinds = [k.strip() for k in a.kinds.split(",") if k.strip()]
    index = []
    for rnd in sorted(set(picks)):
        row = by_round.get(rnd)
        if row is None:
            print(f"[round {rnd}] 无评估记录, 跳过")
            continue
        prev_path = retained_before(a.run, rows, rnd)
        devs = config.DEV_SPLITS[run_split(a.run)]
        for kind in kinds:
            idxs = flips(row, kind)
            if not idxs:
                print(f"[round {rnd}] 没有 {kind} 回合")
                continue
            # 优先取"改动幅度最接近典型"的那几个, 避免抽到极端样本
            idxs = idxs[:a.max]
            for i in idxs:
                seed = devs[i]
                out = os.path.join(a.outroot, f"{a.run}_r{rnd:02d}_{kind}_s{seed}")
                if os.path.exists(os.path.join(out, "meta.json")):
                    print(f"  已存在, 跳过: {out}")
                else:
                    print(f"[round {rnd}] {kind} seed {seed} -> {out}")
                    w, h = (int(x) for x in a.size.lower().split("x"))
                    record.record_one(row["candidate_file"], seed, out, (w, h),
                                      a.fps, 1, a.noise, prev_spec=prev_path)
                index.append(dict(run=a.run, round=rnd, kind=kind, seed=seed,
                                  dev_prev=row["dev_prev"], dev_cand=row["dev_cand"],
                                  p_value=row.get("p_value"), accepted=row["accepted"],
                                  dir=os.path.relpath(out, config.HERE)))

    if index:
        path = os.path.join(a.outroot, f"{a.run}_index.json")
        old = []
        if os.path.exists(path):
            old = json.load(open(path))
        seen = {(d["round"], d["seed"]) for d in index}
        merged = [d for d in old if (d["round"], d["seed"]) not in seen] + index
        with open(path, "w") as f:
            json.dump(sorted(merged, key=lambda d: (d["round"], d["seed"])), f,
                      indent=2, ensure_ascii=False)
        print(f"\n索引 -> {path}")
        for d in index:
            print(f"  r{d['round']:>2} {d['kind']:<6} seed {d['seed']}  "
                  f"dev {d['dev_prev']:.0%}->{d['dev_cand']:.0%}  {d['dir']}")


if __name__ == "__main__":
    main()
