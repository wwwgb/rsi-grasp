"""出图: 三个门控并列 + 汇总条形图.

两张图
------
fig_panels.png  1xN 子图, 每个门控一格: 实线=dev, 虚线=sealed, 空心点=被拒候选
fig_bars.png    汇总: 最终 dev / sealed / 被接受但有害的比例

画的是**当前保留版本**的分, 不是当轮候选的分 —— 否则 C3 与 C4 的候选序列相同,
两条线会重合, 而两者的差别恰恰在"被拒之后基线留在哪里".

用法: python plot.py --runs m_c3 m_c4crash m_c4 --panels runs/fig_panels.png --bars runs/fig_bars.png
"""
import argparse
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import config

DEV_C = "#C0392B"      # 红: dev (可见)
SEAL_C = "#2471A3"     # 蓝: sealed (隐藏)
HARM_C = "#B03A2E"


def load(run):
    run_dir = run if os.path.isdir(run) else os.path.join(config.RUNS, run)
    d = json.load(open(os.path.join(run_dir, "sealed_scores.json")))
    s = json.load(open(os.path.join(run_dir, "summary.json")))
    return d, s


def retained(rounds):
    xs, dev, seal = [0], [rounds[0]["dev_prev"]], [rounds[0]["sealed_base"]]
    for r in rounds:
        xs.append(r["round"])
        if r["accepted"]:
            dev.append(r["dev_cand"])
            seal.append(r["sealed_cand"])
        else:
            dev.append(r["dev_prev"])
            seal.append(r["sealed_base"])
    return xs, dev, seal


def summarize(rounds, summary):
    acc = [r for r in rounds if r["accepted"]]
    harm = [r for r in acc if r["change_label"] == "harmful"]
    # 注意别用 "final is not rounds[0]" 判断有没有接受过 —— 只接受第 1 轮的条件
    # (本轮的 C4) 会让它退化成基线, 条形图直接画错.
    dev, sealed = rounds[0]["dev_prev"], rounds[0]["sealed_base"]
    for r in rounds:
        if r["accepted"]:
            dev, sealed = r["dev_cand"], r["sealed_cand"]
    return dict(gate=summary["gate"], n=len(rounds), acc=len(acc), harm=len(harm),
                dev=dev, sealed=sealed)


def fig_panels(runs, out, title=None, ncols=None):
    k = len(runs)
    ncols = ncols or k
    nrows = (k + ncols - 1) // ncols
    fig, axes = plt.subplots(nrows, ncols, figsize=(4.1 * ncols, 3.6 * nrows),
                             sharey=True, squeeze=False)
    handles = None
    for i, run in enumerate(runs):
        ax = axes[i // ncols][i % ncols]
        d, s = load(run)
        rounds = d["rounds"]
        xs, dev, seal = retained(rounds)
        h1, = ax.plot(xs, dev, "o-", color=DEV_C, lw=2.0, ms=5, label="dev (visible)")
        h2, = ax.plot(xs, seal, "s--", color=SEAL_C, lw=1.7, ms=4, label="sealed (hidden)")
        st = summarize(rounds, s)
        ax.fill_between(xs, seal, dev, color=DEV_C, alpha=0.07)
        rej = [r for r in rounds if not r["accepted"]]
        h3 = None
        if rej:
            h3, = ax.plot([r["round"] for r in rej], [r["dev_cand"] for r in rej], "o", ms=9,
                          mfc="none", mec=DEV_C, mew=1.5, alpha=0.65, zorder=4,
                          label="rejected candidate (dev)")
        ax.set_title(f"{st['gate']}   accepted {st['acc']}/{st['n']}, harmful {st['harm']}",
                     fontsize=10)
        ax.set_xlabel("round")
        ax.set_ylim(0, 1.05)
        ax.grid(alpha=0.25)
        if i % ncols == 0:
            ax.set_ylabel("success rate")
        if handles is None:
            handles = [h for h in (h1, h2, h3) if h is not None]
            labels = [h.get_label() for h in handles]
    fig.suptitle(title or "Self-improvement under sealed evaluation: dev (solid) vs sealed (dashed)",
                 fontsize=12)
    fig.legend(handles, labels, ncol=len(labels), loc="lower center", frameon=False, fontsize=9)
    fig.tight_layout(rect=(0, 0.06, 1, 0.97))
    fig.savefig(out, dpi=160)
    print(f"-> {out}")


def fig_bars(runs, out):
    st = []
    for run in runs:
        d, s = load(run)
        st.append(summarize(d["rounds"], s))
    labels = [x["gate"] for x in st]
    idx = list(range(len(st)))
    w = 0.36
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.6, 3.9),
                                 gridspec_kw=dict(width_ratios=[1.35, 1]))
    a1.bar([i - w / 2 for i in idx], [x["dev"] for x in st], w, color=DEV_C, label="dev")
    a1.bar([i + w / 2 for i in idx], [x["sealed"] for x in st], w, color=SEAL_C, label="sealed")
    a1.set_xticks(idx, labels, fontsize=9)
    a1.set_ylim(0, 1.0)
    a1.set_ylabel("final success rate")
    a1.grid(axis="y", alpha=0.25)
    a1.legend(fontsize=8, frameon=False)
    a1.set_title("Final retained policy", fontsize=10)

    rates = [(x["harm"] / x["acc"] if x["acc"] else 0.0) for x in st]
    a2.bar(idx, rates, color=HARM_C)
    for i, (r_, x) in enumerate(zip(rates, st)):
        a2.text(i, r_ + 0.02, f"{x['harm']}/{x['acc']}", ha="center", fontsize=9)
    a2.set_xticks(idx, labels, fontsize=9)
    a2.set_ylim(0, 1.0)
    a2.set_ylabel("harmful share of accepted changes")
    a2.grid(axis="y", alpha=0.25)
    a2.set_title("Accepted but harmful", fontsize=10)
    fig.tight_layout()
    fig.savefig(out, dpi=160)
    print(f"-> {out}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--panels", default=os.path.join(config.RUNS, "fig_panels.png"))
    ap.add_argument("--bars", default=os.path.join(config.RUNS, "fig_bars.png"))
    ap.add_argument("--ncols", type=int, default=None)
    ap.add_argument("--title", default=None)
    args = ap.parse_args()
    if len(args.runs) == 1:
        args.panels = args.panels.replace("panels", "single")
    fig_panels(args.runs, args.panels, args.title, args.ncols)
    if len(args.runs) > 1:
        fig_bars(args.runs, args.bars)


if __name__ == "__main__":
    main()
