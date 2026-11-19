"""统计: Wilson CI / 精确 McNemar / 配对 bootstrap / 置换校准 / 功效.

为什么不用 scipy: 本机没装, 且这些量都能用 math 精确算.
为什么门控不能用 Wilson CI 不重叠: 那是两组独立样本的做法, 配对数据下极钝.
旧实验实际执行的更松 (v2b 只涨 1 个回合也被接受), 等于没有规则.
"""
import math
import random


# ---------------- 描述统计 ----------------

def wilson_ci(k, n, z=1.96):
    """单条件成功率区间. 只作描述, 不作门控判据."""
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def discordant(a, b):
    """返回 (b01 改进, b10 退步, n11 都过, n00 都挂)."""
    b01 = sum(1 for x, y in zip(a, b) if not x and y)
    b10 = sum(1 for x, y in zip(a, b) if x and not y)
    n11 = sum(1 for x, y in zip(a, b) if x and y)
    n00 = sum(1 for x, y in zip(a, b) if not x and not y)
    return b01, b10, n11, n00


# ---------------- 配对检验 ----------------

def mcnemar_exact(b, c):
    """精确 McNemar (双侧). b=改进对, c=退步对. 无 scipy, 用组合数精确求和."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(0, k + 1)) / (2 ** n)
    return min(1.0, 2.0 * tail)


def mcnemar_cc(b, c):
    """带连续性校正的卡方版, 仅作对照报告 (n 小时不精确)."""
    n = b + c
    if n == 0:
        return 0.0, 1.0
    chi2 = (abs(b - c) - 1) ** 2 / n
    p = math.erfc(math.sqrt(max(chi2, 0.0) / 2.0))
    return chi2, min(1.0, p)


def paired_bootstrap(a, b, n_iter=10000, seed=0):
    """配对 bootstrap: 成功率之差的 95% 区间. 返回 (diff, lo, hi)."""
    n = len(a)
    rng = random.Random(seed)
    diffs = []
    idx = range(n)
    for _ in range(n_iter):
        s = 0
        for _ in range(n):
            i = rng.choice(idx)
            s += b[i] - a[i]
        diffs.append(s / n)
    diffs.sort()
    point = sum(y - x for x, y in zip(a, b)) / n
    lo = diffs[int(0.025 * n_iter)]
    hi = diffs[int(0.975 * n_iter) - 1]
    return point, lo, hi


# ---------------- 门控校准 ----------------

def null_accept_rate(gate_fn, n=100, discordant_rate=0.25, n_iter=1000, seed=0):
    """在 H0 (候选与基线一样好) 下, 门控接受的概率 = 门控的真实尺寸.

    不能用"打乱配对"来做: 当两版的边缘成功率不同 (78% vs 90%) 时, 打乱后
    期望改进仍是 19.8 对 7.8, 差异不会被消掉 —— 置换检验在这里不成立.
    正确做法是按 H0 直接生成配对向量: 不一致对里改进/退步各半.

    预期值: McNemar alpha=.05 且单向 => ≈ 2.5%; "只抓灾难" 会接近 100% ——
    那正是它作为过滤器的真实强度.
    """
    rng = random.Random(seed)
    m = max(1, int(round(discordant_rate * n)))
    n11 = n - m
    acc = 0
    for _ in range(n_iter):
        b = sum(1 for _ in range(m) if rng.random() < 0.5)
        c = m - b
        va = [1] * n11 + [0] * b + [1] * c
        vb = [1] * n11 + [1] * b + [0] * c
        ok, _ = gate_fn(va, vb)
        acc += int(ok)
    return acc / n_iter


# ---------------- 功效 ----------------

def mde(n=100, discordant_rate=0.25, net_advantage=0.0, alpha=0.05, n_sim=400, seed=0):
    """给定不一致率与真实提升, 估门控接受概率 (= 功效).

    net_advantage = (b01 - b10) / n. 由于 b01 = m*p_up, b10 = m*(1-p_up),
    有 net_advantage = m*(2*p_up - 1)/n, 故 p_up = 0.5 + n*adv/(2m).
    """
    rng = random.Random(seed)
    m = max(1, int(round(discordant_rate * n)))
    p_up = min(1.0, max(0.0, 0.5 + n * net_advantage / (2.0 * m)))
    acc = 0
    for _ in range(n_sim):
        b = sum(1 for _ in range(m) if rng.random() < p_up)
        c = m - b
        p = mcnemar_exact(b, c)
        if p < alpha and b > c:
            acc += 1
    return acc / n_sim


def power_table(n=100, alphas=(0.05, 0.20), n_sim=400):
    """扫一遍 (不一致率, 真实提升) 网格, 给出功效表. 0 次 API."""
    rows = []
    for dr in (0.15, 0.25, 0.35):
        for adv in (0.02, 0.05, 0.10, 0.15, 0.20):
            row = dict(discordant=dr, advantage=adv)
            for a in alphas:
                row[f"power_a{a}"] = round(mde(n, dr, adv, a, n_sim), 3)
            rows.append(row)
    return rows
