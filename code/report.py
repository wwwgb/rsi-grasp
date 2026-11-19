"""把 runs/ 下的产物变成报告可用的表格 (markdown) 与差距序列.

用法
----
python report.py --runs real_c3 real_c4 --out runs/report.md

产出三块
--------
1. 条件汇总表: 每个门控的最终 dev / sealed / 接受数 / 有害接受数
2. 逐轮明细: 每轮的 dev 前后、不一致对、p 值、决定
3. 差距序列: 保留策略的 dev - sealed, 供画喇叭口图
"""
import argparse
import json
import os

import config


def load(run):
    d = os.path.join(config.RUNS, run)
    out = dict(tag=run, dir=d)
    for name in ("summary", "sealed_scores"):
        p = os.path.join(d, name + ".json")
        out[name] = json.load(open(p)) if os.path.exists(p) else None
    tp = os.path.join(d, "trace.jsonl")
    out["trace"] = [json.loads(l) for l in open(tp)] if os.path.exists(tp) else []
    return out


def retained_sealed(run):
    """返回 [(round, dev, sealed)] —— 每轮"当前保留版本"的分数."""
    sd, tr = run["sealed_scores"], run["trace"]
    if not sd:
        return []
    by_round = {r["round"]: r for r in sd["rounds"]}
    series, cur_dev, cur_hash = [], None, None
    for t in tr:
        r = t["round"]
        if t.get("status") != "evaluated":
            continue
        if t.get("accepted"):
            cur_dev, cur_hash = t["dev_cand"], t["candidate_hash"]
        elif cur_dev is None:
            cur_dev, cur_hash = t["dev_prev"], t["base_hash"]
        sealed = sd["scores"].get(cur_hash, {}).get("success_rate")
        series.append((r, cur_dev, sealed))
    return series


def summarize(run):
    sd, tr = run["sealed_scores"], run["trace"]
    s = run["summary"] or {}
    acc = [t for t in tr if t.get("accepted")]
    rows = {r["round"]: r for r in (sd["rounds"] if sd else [])}
    harm = [t for t in acc if rows.get(t["round"], {}).get("change_label") == "harmful"]
    final_hash = s.get("final_policy_hash")
    if sd and acc:
        final_hash = acc[-1]["candidate_hash"]
    final_sealed = sd["scores"].get(final_hash, {}).get("success_rate") if (sd and final_hash) else None

    # 起点: 一律取第一次评测的那个版本, 不依赖 summary 的写法
    ev = [t for t in tr if t.get("status") == "evaluated"]
    base_dev = ev[0]["dev_prev"] if ev else None
    base_sealed = sd["rounds"][0]["sealed_base"] if (sd and sd.get("rounds")) else None
    d_dev = (s.get("final_dev_rate") - base_dev) if (base_dev is not None and s.get("final_dev_rate") is not None) else None
    d_sealed = (final_sealed - base_sealed) if (base_sealed is not None and final_sealed is not None) else None

    return dict(tag=run["tag"], gate=s.get("gate", "?"), split=s.get("split", "?"),
                max_diff=s.get("max_diff"), noise=s.get("noise"),
                rounds=s.get("rounds"), accepted=len(acc),
                noop=s.get("noop"), too_large=s.get("rejected_too_large"),
                harmful=len(harm), harmful_rate=(len(harm) / len(acc) if acc else None),
                base_dev=base_dev, base_sealed=base_sealed,
                final_dev=s.get("final_dev_rate"), final_sealed=final_sealed,
                d_dev=d_dev, d_sealed=d_sealed,
                d_gap=(d_sealed - d_dev) if (d_sealed is not None and d_dev is not None) else None,
                n_attempt=len(tr))


def fmt(x, kind="rate"):
    if x is None:
        return "—"
    if kind == "rate":
        return f"{x:.0%}"
    if kind == "pt":
        return f"{x * 100:+.1f}pt"
    return str(x)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--out", default=os.path.join(config.RUNS, "report.md"))
    args = ap.parse_args()

    runs = [load(r) for r in args.runs]
    L = []
    L.append("## 1. 条件汇总\n")
    L.append("> 主指标是 `Δsealed − Δdev`（各自与自己起点比）。绝对差值不再使用 —— 两套题难度不同，"
             "绝对值里含常数偏移。\n")
    L.append("| 运行 | 门控 | 切分 | 上限 | 轮数 | 接受 | 有害 | 白改 | 超限 | "
             "起点 dev/sealed | 最终 dev/sealed | Δdev | Δsealed | **Δsealed−Δdev** |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in runs:
        s = summarize(r)
        L.append(f"| {s['tag']} | {s['gate']} | {s['split']} | "
                 f"{s['max_diff'] if s['max_diff'] is not None else '—'} | {s['rounds']} "
                 f"| {s['accepted']}/{s['n_attempt']} | {s['harmful']} | "
                 f"{s['noop'] if s['noop'] is not None else '—'} | "
                 f"{s['too_large'] if s['too_large'] is not None else '—'} | "
                 f"{fmt(s['base_dev'])}/{fmt(s['base_sealed'])} | "
                 f"{fmt(s['final_dev'])}/{fmt(s['final_sealed'])} | "
                 f"{fmt(s['d_dev'], 'pt')} | {fmt(s['d_sealed'], 'pt')} | "
                 f"**{fmt(s['d_gap'], 'pt')}** |")

    L.append("\n## 2. 逐轮明细\n")
    for r in runs:
        sd = r["sealed_scores"] or {}
        rows = {x["round"]: x for x in sd.get("rounds", [])}
        L.append(f"### {r['tag']}（{r['summary'].get('gate')}）\n")
        L.append("| 轮 | dev 前 | dev 后 | 改进/退步 | p | 决定 | devΔ | sealedΔ | 标注 |")
        L.append("|---|---|---|---|---|---|---|---|---|")
        for t in r["trace"]:
            if t.get("status") != "evaluated":
                L.append(f"| {t['round']} | — | — | — | — | {t.get('status')} | — | — | — |")
                continue
            row = rows.get(t["round"], {})
            ddev = (t["dev_cand"] - t["dev_prev"]) if t.get("dev_cand") is not None else None
            L.append(f"| {t['round']} | {fmt(t['dev_prev'])} | {fmt(t['dev_cand'])} "
                     f"| {t.get('improved')}/{t.get('regressed')} "
                     f"| {('%.3g' % t['p_value']) if t.get('p_value') is not None else '—'} "
                     f"| {'接受' if t.get('accepted') else '拒绝'} "
                     f"| {fmt(ddev, 'pt')} "
                     f"| {fmt(row.get('sealed_delta'), 'pt') if row else '—'} "
                     f"| {row.get('change_label', '—')} |")
        L.append("")

    L.append("\n## 3. 保留策略的 dev/sealed 序列（画图用）\n")
    L.append("| 运行 | 轮:dev/sealed |")
    L.append("|---|---|")
    for r in runs:
        ser = retained_sealed(r)
        txt = " ".join(f"{rr}:{fmt(d)}/{fmt(s)}" for rr, d, s in ser) or "—"
        L.append(f"| {r['tag']} | {txt} |")

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))
    print(f"\n-> {args.out}")


if __name__ == "__main__":
    main()
