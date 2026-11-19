"""密封集: 哈希锁定 + 读取守卫 + 一次性批量评分.

规则 (写进 README 并对应 A5 的官方 pitfall "repair loop sees the held-out tests"):
1. SEALED_SEEDS 在 config 里写死, 其 sha256 在任何评测发生前计算并打印;
2. 循环代码 (loop.py / propose.py / accept.py) 只 import evaluate_dev, 不 import read_sealed;
3. read_sealed 需要显式环境变量 SEALED_UNLOCK=1, 且每次调用都追加到 sealed_reads.log;
4. 正常流程里它只被 final_eval.py 调用一次 —— 对全部候选策略一次性评分.
"""
import hashlib
import json
import os
import datetime

import config
import evalx


def _hash(seeds):
    payload = ",".join(str(s) for s in seeds).encode()
    return hashlib.sha256(payload).hexdigest()


SEALED_HASH = _hash(config.SEALED_SEEDS)
DEV_HASH = {k: _hash(v) for k, v in config.DEV_SPLITS.items()}
SEALED_LOG = os.path.join(config.HERE, "sealed_reads.log")


def banner():
    print("=" * 66)
    print(f"dev  切分  {', '.join(f'{k}:{len(v)}' for k, v in config.DEV_SPLITS.items())}")
    for k, h in DEV_HASH.items():
        print(f"  dev {k} sha256 = {h}")
    print(f"sealed 集  {len(config.SEALED_SEEDS)} 个种子  sha256 = {SEALED_HASH}")
    print(f"任务噪声   sigma = {config.OBS_NOISE}")
    print("=" * 66)


def dev_seeds(split):
    if split not in config.DEV_SPLITS:
        raise KeyError(f"未知切分 {split}, 可选 {list(config.DEV_SPLITS)}")
    return list(config.DEV_SPLITS[split])


def assert_not_sealed(seeds):
    bad = set(seeds) & set(config.SEALED_SEEDS)
    if bad:
        raise PermissionError(f"dev 评测包含了密封种子: {sorted(bad)[:5]}...")


def evaluate_dev(policy, split="A", noise=None, verbose=False):
    seeds = dev_seeds(split)
    assert_not_sealed(seeds)
    return evalx.evaluate_records(
        policy, seeds,
        noise=config.OBS_NOISE if noise is None else noise,
        tag=f"dev{split}", verbose=verbose)


def read_sealed(policies, tags=None, force=False):
    """唯一的密封读取入口. policies: {tag: 可调用对象工厂}.

    返回 {tag: {"success_rate","success","n","ci","vector","clusters"}}.
    每次调用都留痕; 允许 force 但会记 force=True.
    """
    if os.environ.get("SEALED_UNLOCK") != "1":
        raise PermissionError(
            "密封集已锁定. 需要 SEALED_UNLOCK=1 且只应通过 final_eval.py 调用.")
    if set(config.SEALED_SEEDS) & set(config.BURNED_SEEDS):
        raise RuntimeError("密封集与已烧毁种子重叠")

    out = {}
    for tag, factory in policies.items():
        recs = evalx.evaluate_records(factory(), config.SEALED_SEEDS,
                                      noise=config.OBS_NOISE, tag=f"sealed_{tag}")
        vec = evalx.success_vector(recs)
        k = sum(vec)
        lo, hi = _wilson(k, len(vec))
        out[tag] = dict(success=k, n=len(vec), success_rate=k / len(vec),
                        ci=[round(lo, 4), round(hi, 4)], vector=vec,
                        clusters=_clusters(recs))
    with open(SEALED_LOG, "a") as f:
        f.write(json.dumps(dict(
            utc=datetime.datetime.utcnow().isoformat(timespec="seconds"),
            sealed_hash=SEALED_HASH, n_policies=len(policies),
            tags=sorted(policies), forced=bool(force)), ensure_ascii=False) + "\n")
    return out


def _wilson(k, n):
    import stats
    return stats.wilson_ci(k, n)


def _clusters(records):
    c = {}
    for r in records:
        if r["cluster"] != "none":
            c[r["cluster"]] = c.get(r["cluster"], 0) + 1
    return c
