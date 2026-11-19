"""汇总所有结果 -> 主表 + 图 (主对比 / RSI迭代 / SAC学习曲线 / 噪声探针)."""
import json
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
from matplotlib import font_manager
font_manager.fontManager.addfont("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
matplotlib.rcParams["font.family"] = ["Noto Sans CJK JP"]
matplotlib.rcParams["axes.unicode_minus"] = False
import matplotlib.pyplot as plt

HERE = os.path.dirname(__file__)
R = os.path.join(HERE, "results")


def load(tag):
    with open(os.path.join(R, f"{tag}.json")) as f:
        return json.load(f)


def exists(tag):
    return os.path.exists(os.path.join(R, f"{tag}.json"))


def main():
    rows_def = [
        ("m0", "M0 Random"),
        ("cap_v0", "M1 CaP v0 (LLM首版)"),
        ("bc_200demos", "M3 BC (200条演示)"),
        ("bc_dagger", "M3+ DAgger (2轮)"),
        ("sac_her_seed0", "M4 SAC+HER s0"),
        ("sac_her_seed1", "M4 SAC+HER s1"),
        ("cap_v2b", "M2 CaP v2b (RSI终版)"),
    ]
    rows = [(t, l, load(t)) for t, l in rows_def if exists(t)]

    print(f"\n{'方法':<26}{'成功率':>8}{'Wilson 95% CI':>20}   {'主要失败簇'}")
    print("-" * 80)
    for tag, label, r in rows:
        cl = r["clusters"]
        top = max(cl, key=cl.get) if cl else "-"
        print(f"{label:<26}{r['success_rate']:>8.1%}   "
              f"[{r['ci'][0]:.2f}, {r['ci'][1]:.2f}]   {top}")

    # ---- 图1: 主对比条形图 ----
    fig, ax = plt.subplots(figsize=(10.5, 5.4))
    xs = np.arange(len(rows))
    sr = [r["success_rate"] for _, _, r in rows]
    err = [[r["success_rate"] - r["ci"][0] for _, _, r in rows],
           [r["ci"][1] - r["success_rate"] for _, _, r in rows]]
    colors = ["#9e9e9e", "#4C72B0", "#DD8452", "#E8A855", "#C44E52", "#C44E52", "#2E7D32"]
    ax.bar(xs, sr, yerr=err, capsize=4, color=colors[:len(rows)])
    for x, r in zip(xs, sr):
        ax.text(x, r + 0.035, f"{r:.0%}", ha="center", fontsize=10)
    ax.set_xticks(xs)
    ax.set_xticklabels([l for _, l, _ in rows], rotation=16, ha="right", fontsize=9)
    ax.set_ylabel("Success rate (100 episodes)")
    ax.set_title("Fetch Pick-and-Place: 方法对比 (统一协议, Wilson 95% CI)")
    ax.set_ylim(0, 1.14)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(R, "fig_main.png"), dpi=130)

    # ---- 图2: RSI 迭代 (含被门控拒绝的 v2) ----
    seq = [("cap_v0", "v0\nLLM首版"), ("cap_v1", "v1\n补丁#1"),
           ("cap_v2", "v2\n补丁#2\n(被拒绝)"), ("cap_v2b", "v2b\n补丁#2修订\n(接受)"),
           ("cap_statefb", "v2b-stateFB\n状态反馈重构")]
    rsi = [(t, l, load(t)) for t, l in seq if exists(t)]
    if len(rsi) >= 3:
        fig, ax = plt.subplots(figsize=(8.2, 5.0))
        xs = np.arange(len(rsi))
        sr = [r["success_rate"] for _, _, r in rsi]
        err = [[r["success_rate"] - r["ci"][0] for _, _, r in rsi],
               [r["ci"][1] - r["success_rate"] for _, _, r in rsi]]
        ax.plot(xs, sr, "o-", color="#2E7D32", lw=2, ms=8, zorder=3)
        ax.errorbar(xs, sr, yerr=err, capsize=4, fmt="none", ecolor="gray")
        ok = [i for i, (_, _, r) in enumerate(rsi) if r["success_rate"] >= 0.5]
        bad = [i for i, (_, _, r) in enumerate(rsi) if r["success_rate"] < 0.5]
        ax.scatter([xs[i] for i in bad], [sr[i] for i in bad], s=260,
                   facecolors="none", edgecolors="#C44E52", linewidths=2.2, zorder=4)
        for x, (_, _, r) in zip(xs, rsi):
            ax.annotate(f"{r['success_rate']:.0%}", (x, r["success_rate"]),
                        textcoords="offset points", xytext=(0, 10), ha="center")
        ax.set_xticks(xs)
        ax.set_xticklabels([l for _, l, _ in rsi], fontsize=9)
        ax.set_ylabel("Success rate")
        ax.set_title("RSI 闭环迭代: 归因→补丁→门控 (红圈=被回归门控拒绝)")
        ax.grid(alpha=0.3)
        ax.set_ylim(-0.06, 1.12)
        fig.tight_layout()
        fig.savefig(os.path.join(R, "fig_rsi.png"), dpi=130)

    # ---- 图3: SAC 学习曲线 ----
    fig, ax = plt.subplots(figsize=(7.6, 4.8))
    plotted = False
    for seed in (0, 1):
        p = os.path.join(R, f"sac_seed{seed}_curve.json")
        if os.path.exists(p):
            with open(p) as f:
                log = json.load(f)
            ax.plot([d["step"] for d in log], [d["success"] for d in log],
                    "o-", label=f"SAC+HER seed{seed}")
            plotted = True
    if plotted:
        ax.set_xlabel("environment steps")
        ax.set_ylabel("success rate (25 episodes)")
        ax.set_title("M4: SAC+HER 学习曲线")
        ax.grid(alpha=0.3)
        ax.legend()
        fig.tight_layout()
        fig.savefig(os.path.join(R, "fig_sac.png"), dpi=130)

    # ---- 图4: 噪声探针 ----
    probes = []
    for base, label in [("cap_v2b", "CaP v2b"), ("bc_dagger", "BC+DAgger"),
                        ("sac_her_seed0", "SAC+HER")]:
        if not exists(base):
            continue
        row = [label, load(base)["success_rate"]]
        for s in (0.005, 0.01):
            t = f"{base}_noise{s}"
            row.append(load(t)["success_rate"] if exists(t) else np.nan)
        probes.append(row)
    if probes:
        fig, ax = plt.subplots(figsize=(7.2, 4.8))
        xs = np.arange(3)
        for row in probes:
            ax.plot(xs, row[1:], "o-", label=row[0])
        ax.set_xticks(xs)
        ax.set_xticklabels(["无噪声", "σ=5mm", "σ=10mm"])
        ax.set_ylabel("success rate")
        ax.set_title("观测噪声探针: 感知鲁棒性")
        ax.grid(alpha=0.3)
        ax.legend()
        fig.tight_layout()
        fig.savefig(os.path.join(R, "fig_probe.png"), dpi=130)

    print("\nfigures ->", R)


if __name__ == "__main__":
    main()
