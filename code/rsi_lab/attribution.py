"""失败归因报告生成器 (RSI 环的 ③ 站): 从 episode 日志聚类统计, 输出归因假设."""
import json
import os
import sys
import numpy as np

RESULTS = os.path.join(os.path.dirname(__file__), "results")


def load(tag):
    with open(os.path.join(RESULTS, f"{tag}_episodes.json")) as f:
        return json.load(f)


def report(tag):
    eps = load(tag)
    fails = [e for e in eps if not e["success"]]
    print(f"\n{'='*64}\n归因报告: {tag}  (成功 {len(eps)-len(fails)}/{len(eps)})\n{'='*64}")
    clusters = {}
    for e in fails:
        clusters.setdefault(e["cluster"], []).append(e)
    for c, items in sorted(clusters.items(), key=lambda kv: -len(kv[1])):
        n = len(items)
        air = sum(i["goal_in_air"] for i in items)
        disp = float(np.mean([i.get("obj_disp_early", 0) for i in items]))
        fdist = float(np.mean([i["final_obj_goal_dist"] for i in items]))
        held_h = float(np.mean([i.get("max_held_h", 0) for i in items]))
        print(f"- {c}: {n} 例 ({n/len(fails):.0%} of fails) | 目标在空中 {air}/{n} | "
              f"前 20 步物体平均被推移 {disp*100:.1f} cm | 平均最终距离 {fdist*100:.1f} cm | "
              f"平均最高持物高度 {held_h*100:.1f} cm")
    succ = [e for e in eps if e["success"]]
    if succ:
        air_s = sum(e["goal_in_air"] for e in succ)
        n_air = sum(e["goal_in_air"] for e in eps)
        print(f"参照: 空中目标成功率 {air_s}/{n_air}, 桌上目标成功率 "
              f"{len(succ)-air_s}/{len(eps)-n_air}; "
              f"成功例平均重试 {np.mean([e.get('retries',0) for e in succ]):.2f}")
    return clusters


if __name__ == "__main__":
    report(sys.argv[1] if len(sys.argv) > 1 else "cap_v0")
