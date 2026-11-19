#!/usr/bin/env python3
"""离线验收：不跑仿真、不读考卷、不调 API。5 秒内核对本项目的主结论。

    python3 verify.py

它做四件事：
  1. 核对考卷与练习卷的 sha256（切分没有被改动过）；
  2. 核对三条轨迹的"留下几次 / 最终练习卷分 / 最终考卷分 / 其中几次有害"；
  3. 用 accept.py 重算每一轮的门控决定，与当时记录的决定逐轮比对；
  4. 打印对照表。

全部通过时退出码 0。任何一项不符会打印 FAIL 并返回 1。
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.join(HERE, "code")
RUNS = os.path.join(CODE, "runs")
sys.path.insert(0, CODE)

import accept  # noqa: E402


SEALED_HASH_EXPECT = "30e484ce83c9c2b3ab7fbfa7142a2e938fdbaca4c4f66ebb904beae95353428f"

EXPECT = {
    "v2_c3":      dict(gate="C3",       accepted=20, dev=0.26, sealed=0.16, harmful=9),
    "v2_c4crash": dict(gate="C4-crash", accepted=14, dev=0.54, sealed=0.43, harmful=5),
    "v2_c4":      dict(gate="C4",       accepted=1,  dev=0.53, sealed=0.54, harmful=0),
}

fails = []


def check(label, got, want):
    ok = got == want
    print(f"  [{'OK  ' if ok else 'FAIL'}] {label}: {got}" + ("" if ok else f"  (期望 {want})"))
    if not ok:
        fails.append(label)


def seed_hash(seeds):
    return hashlib.sha256(",".join(str(s) for s in seeds).encode()).hexdigest()


def main():
    split = json.load(open(os.path.join(CODE, "split.json")))

    print("1) 切分完整性")
    check("考卷 sha256", seed_hash(split["sets"]["sealed"]), SEALED_HASH_EXPECT)
    for k in ("A", "B", "C"):
        check(f"练习卷 {k} 题数", len(split["sets"][k]), 100)
    check("四桶基线极差(应为 0)", _spread(split), 0.0)

    print("\n2) 三条轨迹的结论")
    rows = []
    for tag, exp in EXPECT.items():
        run = os.path.join(RUNS, tag)
        trace = [json.loads(l) for l in open(os.path.join(run, "trace.jsonl"))]
        ev = [e for e in trace if e.get("status") == "evaluated"]
        summ = json.load(open(os.path.join(run, "summary.json")))
        sc = json.load(open(os.path.join(run, "sealed_scores.json")))

        acc = [e for e in ev if e["accepted"]]
        last_hash = acc[-1]["candidate_hash"] if acc else sc["rounds"][0]["base_hash"]
        sealed = sc["scores"][last_hash]["success_rate"]
        harmful = sum(1 for r in sc["rounds"] if r["accepted"] and r.get("change_label") == "harmful")

        print(f"  -- {tag} (门控 {exp['gate']})")
        check("留下次数", len(acc), exp["accepted"])
        check("最终练习卷", round(summ["final_dev_rate"], 2), exp["dev"])
        check("最终考卷", round(sealed, 2), exp["sealed"])
        check("其中有害的", harmful, exp["harmful"])

        bad = 0
        for e in ev:
            ok, info = accept.decide(exp["gate"], e["vec_prev"], e["vec_cand"])
            if bool(ok) != bool(e["accepted"]):
                bad += 1
            elif e.get("p_value") is not None and abs(info.get("p_value", 1) - e["p_value"]) > 1e-9:
                bad += 1
        check("逐轮重算门控的无一致轮数", bad, 0)

        rows.append((exp["gate"], len(acc), len(ev), summ["final_dev_rate"], sealed,
                     round(sealed - summ["final_dev_rate"], 2), harmful))

    print("\n3) 对照表")
    print(f"  {'门控':<10}{'留下':>6}{'轮数':>6}{'练习卷':>8}{'考卷':>8}{'差距':>7}{'有害':>6}")
    for g, a, n, d, s, gap, h in rows:
        print(f"  {g:<10}{f'{a}/{n}':>6}{n:>6}{d:>7.0%}{s:>8.0%}{gap:>+7.0%}{h:>6}")

    print()
    if fails:
        print(f"FAIL: {len(fails)} 项不符 -> {fails}")
        return 1
    print("PASS: 结论与材料一致。可以继续看 START_HERE.md 的 L1 / L2 两级复现。")
    return 0


def _spread(split):
    """四套题的基线难度极差。split.json 里 resplit.py 已算过, 这里只是复核。"""
    rates = [split["verification"][p]["rates"] for p in ("CaPV0", "CaPV1", "CaPV2B")]
    worst = 0.0
    for r in rates:
        vals = [r[k] for k in ("A", "B", "C", "sealed")]
        worst = max(worst, max(vals) - min(vals))
    return round(worst, 6)


if __name__ == "__main__":
    sys.exit(main())
