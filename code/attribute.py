"""失败归因: 把 dev 上的失败回合聚成簇, 生成给模型看的归因报告.

沿用旧 attribution.py 的输出形态 (簇 × 目标类型交叉统计 -> 归因假设),
但加了一条旧实验没有的检查: **簇标签与被怀疑的谓词要交叉验证**.

旧实验的教训: v2 的 98 例被标成 slip(滑落), 但 max_held_h 全是 0.025 (=桌面高度),
物体从未离桌 —— 真实原因是"空夹被误判为抓住", 而分类器读的正是那个坏掉的 held 谓词.
这里对 slip 簇做同样的自检: 若最高持物高度 < 1cm, 标为 slip? 并提示谓词可疑.
"""
import numpy as np

SUSPECT_H = 0.01

HINTS = {
    "grasp_fail": "抓取段失败: 夹爪没合上、或悬停在物体上方没下降、或夹爪朝向不对",
    "slip": "抓起来又掉了: 运输速度过快 / 松爪时机过早 / 夹持力不足",
    "place_offset": "放到位置附近但不达标: 终点容差太大 / 到位前就松爪 / 缺少最后微调",
    "transport_fail": "运输途中偏航: 目标被遮挡 / 没有闭环重读位姿 / 只做一次直线插值",
    "policy_error": "策略代码抛异常: 语法/维度/NaN, 直接判失败",
}


def report(records, max_clusters=4):
    fails = [r for r in records if not r["success"]]
    n = len(records)
    lines = [f"dev 评测: 成功 {n - len(fails)}/{n} ({1 - len(fails) / n:.0%})"]

    if not fails:
        return "\n".join(lines + ["没有任何失败回合, 无可归因。"])

    clusters = {}
    for r in fails:
        clusters.setdefault(r["cluster"], []).append(r)

    lines.append(f"失败 {len(fails)} 例, 分为 {len(clusters)} 簇:")
    for c, items in sorted(clusters.items(), key=lambda kv: -len(kv[1]))[:max_clusters]:
        k = len(items)
        air = sum(1 for i in items if i["goal_in_air"])
        disp = float(np.mean([i.get("obj_disp_early", 0) for i in items])) * 100
        dist = float(np.mean([i["final_obj_goal_dist"] for i in items])) * 100
        held = float(np.mean([i.get("max_held_h", 0) for i in items])) * 100
        flag = ""
        if c == "slip" and held < SUSPECT_H * 100:
            flag = "  <-- 注意: 最高持物高度≈0, 疑为'空夹被误判为抓住', 不是真滑落"
        lines.append(
            f"- {c}: {k} 例 ({k / len(fails):.0%}) | 目标悬空 {air}/{k} | "
            f"前20步推移 {disp:.1f}cm | 终距 {dist:.1f}cm | 最高持物 {held:.1f}cm "
            f"| 提示: {HINTS.get(c, '未分类')}{flag}")

    succ = [r for r in records if r["success"]]
    n_air = sum(1 for r in records if r["goal_in_air"])
    air_s = sum(1 for r in succ if r["goal_in_air"])
    lines.append(f"参照: 悬空目标 {air_s}/{n_air}, 桌面目标 {len(succ) - air_s}/{n - n_air}")

    top = max(clusters, key=lambda c: len(clusters[c]))
    lines.append(f"归因假设: 优先修「{top}」, 它占失败的 "
                 f"{len(clusters[top]) / len(fails):.0%}。其余簇先不动, 避免一次改太多。")
    return "\n".join(lines)


def clusters_of(records):
    c = {}
    for r in records:
        if r["cluster"] != "none":
            c[r["cluster"]] = c.get(r["cluster"], 0) + 1
    return c
