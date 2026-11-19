"""重新切题: 让练习卷和考卷难度拉平 (配对分层切分).

问题
----
v1 的切分是"随手取 100 个连续种子": dev = 1234-1333, sealed = 5000-5099.
结果是同一个策略在两套题上差 7 分 (24% vs 31%). 于是"练习卷减考卷"这个数
天生带一个常数偏移, 既不能解释, 也不能比较.

为什么不能靠"多试几组直到看起来差不多"
----------------------------------------
那是用随机数调参, 换一批又歪, 而且没法审计.

做法: 按"多个策略的解出组合"分层, 桶内等量分配
----------------------------------------------
1. 在一个全新的种子池上, 逐题跑 K 个基线策略, 每题得到一个 K 位标签
   (例如 CaPV0/CaPV1/CaPV2B 三题都对 = (1,1,1));
2. 按标签分组 —— 同一组里的题"难度画像"相同;
3. 在每组内部打乱, 平均发给 4 个桶 (练习卷 A/B/C + 考卷).

于是四个桶的**组成完全相同**, 所以这 K 个策略在每个桶上的分数也**完全相同**,
不是"接近", 是按构造相等. 这是关键: 只按一个策略分层, 只保证那一个策略相等
(实测: 只按 CaPV0 分层, CaPV0 四桶都是 30%, 但 CaPV1 极差 16pt).

为什么要 3 套练习卷: 确定性策略下"跑 3 个随机种子"不成立 (同策略同种子永远
同一结果). 真正要测的是"审批判定稳不稳", 所以需要 3 套互不相交的练习卷.

用法
----
    /usr/bin/python3 resplit.py --workers 16 --stratify CaPV0 CaPV1 CaPV2B

产出
----
    split.json        新切分 + 哈希 + 校验数字 (config.py 从这里读)
    split_scan.json   逐种子 x 逐策略的标签 (审计用, 证明分层来源)
"""
import argparse
import datetime
import hashlib
import json
import multiprocessing as mp
import os
import random
import sys

import config
import evalx
import cap_policies

HERE = config.HERE
SLOTS = ("A", "B", "C", "sealed")

_NAMES = None        # 由 initializer 注入 (fork 后即可用)
_ACTS = None


def _init(class_names):
    global _NAMES, _ACTS
    _NAMES = list(class_names)
    _ACTS = {n: getattr(cap_policies, n)().act for n in _NAMES}


def _task(seed):
    """跑一个种子, 返回该题在全部策略下的标签元组."""
    import numpy as np
    import common

    labels = []
    for name in _NAMES:
        act = _ACTS[name]
        env = common.make_env(seed=seed)
        ok = 0
        try:
            obs, info = env.reset()
            rng = np.random.default_rng(seed + 99991)
            done, step = False, 0
            while not done:
                p = common.parse_obs(obs)
                p = {k: (v + rng.normal(0, config.OBS_NOISE, v.shape)).copy()
                     for k, v in p.items()}
                obs, r, term, trunc, info = env.step(act(p, info, step))
                step += 1
                done = bool(term or trunc)
            ok = int(info["is_success"])
        except Exception as e:
            print(f"[seed {seed}/{name}] {type(e).__name__}: {e}", file=sys.stderr)
        finally:
            env.close()
        labels.append(ok)
    return seed, tuple(labels)


def hash_seeds(seeds):
    return hashlib.sha256(",".join(str(s) for s in seeds).encode()).hexdigest()


def scan(pool, workers, class_names):
    with mp.Pool(workers, initializer=_init, initargs=(class_names,)) as proc:
        out = proc.map(_task, pool, chunksize=4)
    return dict(out)


def water_fill(caps, total, frac=1.0):
    """配额分配, 每格取 4 的倍数 (4 个桶要等量).

    frac: 从每组里抽取的比例. 1.0 会把小容量的"稀有组合"过度采样,
    使整体难度分布偏移 (实测: CaPV2B 从 79% 掉到 55%, 三个策略被拉平到 46/54/55),
    所以默认按比例抽, 保证"匹配"和"代表原分布"同时成立.
    """
    quota = {k: 4 * int(caps[k] * frac // 4) for k in caps}
    remaining = total - sum(quota.values())
    order = sorted(caps, key=lambda k: -caps[k])
    while remaining >= 4:                     # 余量补给容量最大的组
        progressed = False
        for k in order:
            if remaining < 4:
                break
            if quota[k] + 4 <= caps[k]:
                quota[k] += 4
                remaining -= 4
                progressed = True
        if not progressed:
            break
    return quota


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pool", nargs=2, type=int, default=[2000, 4999],
                    help="候选种子池 [起, 止] 闭区间; 默认 2000-4999, 从未被试过")
    ap.add_argument("--per-set", type=int, default=100)
    ap.add_argument("--stratify", nargs="+", default=["CaPV0", "CaPV1", "CaPV2B"],
                    help="用来定义难度画像的策略; 越多越稳, 也越慢")
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--version", type=int, default=3)
    ap.add_argument("--no-cache", action="store_true", help="忽略逐题扫描缓存, 重新扫")
    ap.add_argument("--out", default=os.path.join(HERE, "split.json"))
    args = ap.parse_args()

    lo, hi = args.pool
    pool = [s for s in range(lo, hi + 1)
            if s not in config.BURNED_SEEDS and s not in config.LEGACY_SEALED]
    total = args.per_set * len(SLOTS)
    print(f"种子池 {lo}-{hi}: {len(pool)} 个; 需要 {total} 个 ({args.per_set}/桶 × 4 桶)")
    print(f"分层依据: {', '.join(args.stratify)}")

    cache_path = os.path.join(HERE, "split_scan_cache.json")
    labels = None
    if os.path.exists(cache_path) and not args.no_cache:
        c = json.load(open(cache_path))
        if (c.get("pool") == [lo, hi] and c.get("stratify") == args.stratify
                and c.get("noise") == config.OBS_NOISE
                and len(c.get("labels", {})) == len(pool)):
            labels = {int(k): tuple(v) for k, v in c["labels"].items()}
            print("复用逐题扫描缓存 (种子/策略/噪声一致)")

    if labels is None:
        labels = scan(pool, args.workers, args.stratify)
        with open(cache_path, "w") as f:
            json.dump(dict(pool=[lo, hi], stratify=args.stratify,
                           noise=config.OBS_NOISE,
                           labels={str(s): list(labels[s]) for s in pool}), f)
    cells = {}
    for s in pool:
        cells.setdefault(labels[s], []).append(s)
    print(f"扫描完成: {len(cells)} 个标签组")
    for c in sorted(cells, key=lambda c: -len(cells[c])):
        print(f"   {c}  {len(cells[c]):>5}")

    caps = {c: len(v) for c, v in cells.items()}
    frac = min(1.0, total / max(1, len(pool)))
    quota = water_fill(caps, total, frac)
    got = sum(quota.values())
    if got < total:
        raise SystemExit(f"容量不足: 只能取 {got} 个 (需要 {total})")

    rng = random.Random(17)
    sets = {k: [] for k in SLOTS}
    for c, seeds in cells.items():
        q = quota[c]
        if not q:
            continue
        shuffled = list(seeds)
        rng.shuffle(shuffled)
        take = shuffled[:q]
        piece = q // len(SLOTS)
        for i, slot in enumerate(SLOTS):
            sets[slot].extend(take[i * piece:(i + 1) * piece])
    for k in SLOTS:
        sets[k].sort()
        assert len(sets[k]) == args.per_set, (k, len(sets[k]))

    print("\n交叉验证 (每个集合 100 回合):")
    print(f"{'策略':<10}" + "".join(f"{k:>9}" for k in SLOTS) + f"{'极差':>8}")
    print("-" * 54)
    verify = {}
    for name in args.stratify:
        rates = {}
        for k in SLOTS:
            recs = evalx.evaluate_records(getattr(cap_policies, name)(),
                                          sets[k], noise=config.OBS_NOISE)
            rates[k] = sum(r["success"] for r in recs) / len(recs)
        spread = max(rates.values()) - min(rates.values())
        verify[name] = dict(rates=rates, spread=spread)
        print(f"{name:<10}" + "".join(f"{rates[k]:>9.0%}" for k in SLOTS)
              + f"{spread * 100:>7.0f}pt")

    doc = dict(
        version=args.version,
        created=datetime.datetime.now().isoformat(timespec="seconds"),
        note=("配对分层切分: 按" + "/".join(args.stratify) + " 的解出组合分组, "
              "组内按比例取题、四桶等量分配; 故各集合的组成完全相同, "
              "这些策略在每个集合上的分数按构造相等, 且整体难度分布与原池一致"),
        noise=config.OBS_NOISE,
        per_set=args.per_set,
        stratify=args.stratify,
        pool=[lo, hi],
        cells={str(c): len(v) for c, v in cells.items()},
        alloc=dict(frac=round(frac, 4), quota={str(k): v for k, v in quota.items()}),
        sets={k: sets[k] for k in SLOTS},
        hashes={k: hash_seeds(sets[k]) for k in SLOTS},
        verification=verify,
        scan=dict(n_pool=len(pool), n_cells=len(cells)),
    )
    with open(args.out, "w") as f:
        json.dump(doc, f, indent=1, ensure_ascii=False)
    with open(os.path.join(HERE, "split_scan.json"), "w") as f:
        json.dump({str(s): list(labels[s]) for s in pool}, f)

    print("\n哈希:")
    for k in SLOTS:
        print(f"  {k:<7}{doc['hashes'][k]}")
    print(f"\n-> {args.out}")


if __name__ == "__main__":
    main()
