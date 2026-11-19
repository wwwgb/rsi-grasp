#!/usr/bin/env python3
"""重跑仿真：把一个策略 .py 放到练习卷上评一遍，打印成功率与失败簇。

    python3 reeval.py --policy code/outbox/v2_c4_r01.py --split A

依赖 mujoco + gymnasium-robotics。100 个回合约 11 秒，无需 GPU、无需训练。
这里只碰练习卷。考卷必须走 final_eval.py（唯一的密封读取入口），
因为读一次就少一次"没被看过"的资格。

预期：v2_c4_r01.py 在 A 卷上 53%，v2_c4crash_r01.py 在 A 卷上 30%。
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.join(HERE, "code")
os.environ.setdefault("RSI_LAB", os.path.join(CODE, "rsi_lab"))
sys.path.insert(0, CODE)

import config    # noqa: E402
import evalx     # noqa: E402
import make_policy  # noqa: E402
import sealed    # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--policy", required=True, help="一个 .py 文件（含 class Gen）")
    ap.add_argument("--split", default="A", choices=["A", "B", "C"])
    ap.add_argument("--noise", type=float, default=config.OBS_NOISE)
    ap.add_argument("--limit", type=int, default=0, help="只评前 N 个种子（0=全部 100）")
    ap.add_argument("--dump-vec", default=None, help="把逐题 0/1 向量写到这个 json")
    args = ap.parse_args()

    src = open(args.policy).read()
    cand = make_policy.build(src, "reeval", [], base_src=None, max_diff=None)

    seeds = sealed.dev_seeds(args.split)
    if args.limit:
        seeds = seeds[: args.limit]
    records = evalx.evaluate_records(cand["factory"](), seeds,
                                     noise=args.noise, tag=args.split)

    vec = evalx.success_vector(records)
    print(f"\n练习卷 {args.split}  {len(vec)} 题  sigma={args.noise}")
    print(f"  成功率 {sum(vec) / len(vec):.0%}  ({sum(vec)}/{len(vec)})")
    clusters = {}
    for r in records:
        if not r["success"]:
            clusters[r["cluster"]] = clusters.get(r["cluster"], 0) + 1
    print(f"  失败簇 {clusters}")
    print(f"  策略 hash {cand['hash']}")
    if args.dump_vec:
        with open(args.dump_vec, "w") as f:
            json.dump(vec, f)
        print(f"  逐题向量 -> {args.dump_vec}")


if __name__ == "__main__":
    main()
