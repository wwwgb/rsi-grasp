"""门控: 给定同一批种子上的新旧两版逐题结果, 决定是否接受这次改动.

四档 (对应方案里的四条条件):
  C3          全接受           —— 官方 brief 原版 "retain-if-pass", 无方法层门控
  C4-crash    只抓灾难         —— 旧实验实际执行的规则 (跌超 10pt 才拒)
  C4          配对 McNemar     —— 本项目主张 (alpha=0.05)
  C4-lenient  配对 McNemar 松版 —— 用于画"松紧 vs 收益"的 trade-off 曲线

关键区分: "单题层"与"方法层".
  单题层不做统计 (n=1). 一次改动是否保留, 是方法层的决定, 落在这里.
"""
import stats

ALPHA = 0.05
CRASH_DROP = 0.10


def _base_info(a, b):
    b01, b10, n11, n00 = stats.discordant(a, b)
    return dict(
        rate_prev=sum(a) / len(a), rate_cand=sum(b) / len(b),
        improved=b01, regressed=b10, both_pass=n11, both_fail=n00,
        n=len(a),
    )


def gate_accept_all(a, b, alpha=ALPHA):
    info = _base_info(a, b)
    info.update(decision="accept", reason="C3 无门控")
    return True, info


def gate_crash(a, b, alpha=ALPHA):
    info = _base_info(a, b)
    drop = info["rate_prev"] - info["rate_cand"]
    if drop > CRASH_DROP:
        info.update(decision="reject", reason=f"跌幅 {drop:+.0%} 超过 {CRASH_DROP:.0%}")
        return False, info
    info.update(decision="accept", reason=f"跌幅 {drop:+.0%} 未触发灾难阈值")
    return True, info


def _mcnemar(alpha):
    def gate(a, b, _alpha=None):
        info = _base_info(a, b)
        p = stats.mcnemar_exact(info["improved"], info["regressed"])
        info["p_value"] = p
        info["alpha"] = alpha
        if info["improved"] + info["regressed"] == 0:
            info.update(decision="reject", reason="无任何不一致对, 改动等于没改")
            return False, info
        if p < alpha and info["improved"] > info["regressed"]:
            info.update(decision="accept",
                        reason=f"p={p:.3f} < {alpha}, 改进 {info['improved']} vs 退步 {info['regressed']}")
            return True, info
        info.update(decision="reject",
                    reason=f"p={p:.3f} >= {alpha} 或方向不为正 (改进 {info['improved']} vs 退步 {info['regressed']})")
        return False, info
    return gate


GATES = {
    "C3": gate_accept_all,
    "C4-crash": gate_crash,
    "C4": _mcnemar(ALPHA),
    "C4-lenient": _mcnemar(0.20),
}


def decide(gate_name, a, b):
    if gate_name not in GATES:
        raise KeyError(f"未知门控 {gate_name}, 可选 {list(GATES)}")
    return GATES[gate_name](a, b)


def label_change(dev_delta, sealed_delta, tol=0.0):
    """对一次改动做三级标注 (在密封分已知之后, 只用于分析)."""
    if sealed_delta > tol:
        return "helpful"
    if sealed_delta < -tol:
        return "harmful"
    return "neutral"
