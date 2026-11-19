"""CaP 三个版本: v0 = LLM 首版 (朴素缺陷保留), v1/v2 = RSI 补丁.

每个版本头部注释 = 该次补丁对应的失败归因 (模拟 LLM 在环: 归因报告 -> 代码 diff).

物理常量 (在 gymnasium-robotics 1.2.4 实测校准):
- 动作第 4 维: +1 = 张开夹爪 (指宽和 0.100), -1 = 闭合 (0.003)
- 桌面高度 0.4, 物体中心初始 z = 0.425, 目标 z ∈ [0.425, 0.872]
- 已持物判定: 指宽和 < 0.075 且 ||obj - grip|| < 0.085
"""
import numpy as np
from common import TABLE_Z

CLOSED_SUM = 0.075
OPEN, CLOSE = 1.0, -1.0


def held(p):
    """闭合 且 物体在指间."""
    return bool(p["gstate"].sum() < CLOSED_SUM and
                np.linalg.norm(p["obj"] - p["grip"]) < 0.085)


class BaseCaP:
    K = 8.0  # P 增益: action = clip(K * (target - grip), -1, 1), 1 unit = 5cm mocap

    def __init__(self):
        self.reset()

    def reset(self):
        self.phase = "init"
        self.t = 0
        self.stash = {}
        self.last_debug = dict(retries=0)

    def act(self, parsed, info, step):
        if step == 0:
            self.reset()
        a = self.step(parsed, info, step)
        return a

    def move_to(self, p, target, slow=1.0):
        delta = np.asarray(target) - p["grip"]
        a = np.clip(self.K * slow * delta, -1, 1)
        return np.array([a[0], a[1], a[2], self.gripper_cmd])

    def at(self, p, target, tol=0.012):
        return bool(np.linalg.norm(np.asarray(target) - p["grip"]) < tol)

    gripper_cmd = 0.0


class CaPV0(BaseCaP):
    """LLM 首版. 朴素点 (评测后由失败日志确认):
    - 物体位姿只在开局读一次, 后续用过期坐标
    - 固定节拍, 无抓取确认, 无重试
    - 运输段竖直猛拉, 易滑落
    - 末尾无条件松爪 (空中目标必然掉落)
    """

    def step(self, p, info, step):
        obj0 = self.stash.setdefault("obj0", p["obj"].copy())
        goal = p["goal"]
        if self.phase == "init":
            self.phase, self.t, self.hover = "hover", 0, obj0 + [0, 0, 0.10]
        if self.phase == "hover":
            self.t += 1
            self.gripper_cmd = OPEN
            if self.at(p, self.hover) or self.t >= 12:
                self.phase, self.t, self.target = "descend", 0, obj0 + [0, 0, 0.02]
            return self.move_to(p, self.hover)
        if self.phase == "descend":
            self.t += 1
            self.gripper_cmd = OPEN
            if self.t >= 5:
                self.phase, self.t = "close", 0
            return self.move_to(p, self.target)
        if self.phase == "close":
            self.t += 1
            self.gripper_cmd = CLOSE
            if self.t >= 5:
                self.phase, self.t = "lift", 0
            return np.array([0, 0, 0, CLOSE])
        if self.phase == "lift":
            self.t += 1
            self.gripper_cmd = CLOSE
            if self.t >= 4:
                self.phase, self.t, self.over = "over_goal", 0, goal + [0, 0, 0.08]
            return np.array([0, 0, 0.5, CLOSE])
        if self.phase == "over_goal":
            self.t += 1
            self.gripper_cmd = CLOSE
            if self.at(p, self.over) or self.t >= 12:
                self.phase, self.t, self.place_t = "place", 0, goal + [0, 0, 0.02]
            return self.move_to(p, self.over)
        if self.phase == "place":
            self.t += 1
            self.gripper_cmd = CLOSE
            if self.t >= 4:
                self.phase, self.t = "open", 0
            return self.move_to(p, self.place_t)
        if self.phase == "open":
            self.t += 1
            self.gripper_cmd = OPEN
            if self.t >= 3:
                self.phase = "done"
            return np.array([0, 0, 0, OPEN])
        self.gripper_cmd = OPEN
        return np.array([0, 0, 0, OPEN])


class CaPV1(BaseCaP):
    """RSI 补丁 #1 — 针对 v0 失败日志:
    grasp_fail 簇 (推走/抓空): 接近与下降段全程闭环重读物体位姿 (伺服),
        降到物体中心而非 +0.02; 抓取后指宽+指间判定确认 (held), 失败重试 ≤2;
    slip 簇: 提升减速 (0.35), 运输 P 控制平滑移动;
    place_offset/空中目标簇: 目标悬空 (z > 桌面+5cm) 时到点后保持不松爪;
        桌上目标先降到位再慢松爪.
    """

    def step(self, p, info, step):
        goal = p["goal"]
        goal_in_air = goal[2] > TABLE_Z + 0.05
        if self.phase == "init":
            self.phase, self.t = "hover", 0
        if self.phase == "hover":
            self.t += 1
            self.gripper_cmd = OPEN
            hover = p["obj"] + [0, 0, 0.10]
            if self.at(p, hover) or self.t >= 10:
                self.phase, self.t = "descend", 0
            return self.move_to(p, hover)
        if self.phase == "descend":
            self.t += 1
            self.gripper_cmd = OPEN
            target = p["obj"]                     # 闭环伺服到中心
            if self.at(p, target, tol=0.012) or self.t >= 6:
                self.phase, self.t = "close", 0
            return self.move_to(p, target, slow=0.6)
        if self.phase == "close":
            self.t += 1
            self.gripper_cmd = CLOSE
            if self.t >= 5:
                if held(p):
                    self.phase, self.t = "lift", 0
                else:
                    self.last_debug["retries"] += 1
                    if self.stash.setdefault("retry", 0) + 1 >= 2:
                        self.phase = "give_up"
                    else:
                        self.stash["retry"] += 1
                        self.phase, self.t = "hover", 0
            return np.array([0, 0, 0, CLOSE])
        if self.phase == "lift":
            self.t += 1
            self.gripper_cmd = CLOSE
            if self.t >= 5:
                self.phase, self.t = "transport", 0
            return np.array([0, 0, 0.35, CLOSE])
        if self.phase == "transport":
            self.t += 1
            self.gripper_cmd = CLOSE
            tgt = goal + [0, 0, 0.04]
            if self.at(p, tgt, tol=0.015) or self.t >= 12:
                self.phase, self.t = ("hold" if goal_in_air else "place"), 0
            return self.move_to(p, tgt, slow=0.8)
        if self.phase == "hold":
            self.t += 1
            self.gripper_cmd = CLOSE
            return self.move_to(p, goal, slow=0.6)
        if self.phase == "place":
            self.t += 1
            self.gripper_cmd = CLOSE
            tgt = goal + [0, 0, 0.025]
            if self.at(p, tgt, tol=0.015) or self.t >= 6:
                self.phase, self.t = "open", 0
            return self.move_to(p, tgt, slow=0.6)
        if self.phase == "open":
            self.t += 1
            self.gripper_cmd = OPEN
            return np.array([0, 0, 0, OPEN])
        self.gripper_cmd = OPEN
        return np.array([0, 0, 0, OPEN])


class CaPV2(BaseCaP):
    """RSI 补丁 #2 — 针对 v1 残余失败:
    grasp_fail 残余 (斜向接近推走物体): 垂直优先 — 先把 xy 伺服到物体正上方,
        再纯垂直下降; 重试时先抬高再重抓;
    timeout/transport_fail 簇: 步数预算感知 — 剩余步数 < 14 且未抓到时放弃重试;
        运输段直接 P 控制到 goal+0.03 而非分段;
    place_offset 残余: 桌上目标放置高度 0.02, 松爪后回撤防碰倒;
        到达容差收紧 (0.012).
    """

    def step(self, p, info, step):
        goal = p["goal"]
        goal_in_air = goal[2] > TABLE_Z + 0.05
        remain = 50 - step
        if self.phase == "init":
            self.phase, self.t = "align", 0
        if self.phase == "align":
            self.t += 1
            self.gripper_cmd = OPEN
            above = np.array([p["obj"][0], p["obj"][1], TABLE_Z + 0.16])
            xy_err = float(np.linalg.norm(above[:2] - p["grip"][:2]))
            if (xy_err < 0.015 and self.at(p, above, tol=0.02)) or self.t >= 10:
                self.phase, self.t = "descend", 0
            return self.move_to(p, above)
        if self.phase == "descend":
            self.t += 1
            self.gripper_cmd = OPEN
            target = p["obj"].copy()
            if self.at(p, target, tol=0.012) or self.t >= 6:
                self.phase, self.t = "close", 0
            return self.move_to(p, target, slow=0.6)
        if self.phase == "close":
            self.t += 1
            self.gripper_cmd = CLOSE
            if self.t >= 5:
                if held(p):
                    self.phase, self.t = "lift", 0
                elif self.stash.setdefault("retry", 0) + 1 >= 2 or remain < 16:
                    self.stash["retry"] = 2
                    self.phase, self.t = "lift", 0     # 最后机会直接抬
                else:
                    self.stash["retry"] += 1
                    self.last_debug["retries"] += 1
                    self.phase, self.t = "re_up", 0
            return np.array([0, 0, 0, CLOSE])
        if self.phase == "re_up":
            self.t += 1
            self.gripper_cmd = OPEN
            up = p["grip"] + [0, 0, 0.07]
            if self.t >= 3:
                self.phase, self.t = "align", 0
            return self.move_to(p, up)
        if self.phase == "lift":
            self.t += 1
            self.gripper_cmd = CLOSE
            if self.t >= 5:
                self.phase, self.t = "transport", 0
            return np.array([0, 0, 0.35, CLOSE])
        if self.phase == "transport":
            self.t += 1
            self.gripper_cmd = CLOSE
            tgt = goal + [0, 0, 0.03]
            if self.at(p, tgt, tol=0.014) or self.t >= 11:
                self.phase, self.t = ("hold" if goal_in_air else "place"), 0
            return self.move_to(p, tgt, slow=0.9)
        if self.phase == "hold":
            self.t += 1
            self.gripper_cmd = CLOSE
            return self.move_to(p, goal, slow=0.6)
        if self.phase == "place":
            self.t += 1
            self.gripper_cmd = CLOSE
            tgt = goal + [0, 0, 0.02]
            if self.at(p, tgt, tol=0.012) or self.t >= 6:
                self.phase, self.t = "open", 0
            return self.move_to(p, tgt, slow=0.6)
        if self.phase == "open":
            self.t += 1
            self.gripper_cmd = OPEN
            if self.t == 2:
                self.phase = "retreat"
            return np.array([0, 0, 0, OPEN])
        if self.phase == "retreat":
            self.t += 1
            self.gripper_cmd = OPEN
            return np.array([0, 0, 0.2, OPEN])
        self.gripper_cmd = OPEN
        return np.array([0, 0, 0, OPEN])


class CaPV2B(BaseCaP):
    """RSI 补丁 #2b (v2 被门控拒绝后的修订版).

    v2 归因: (a) 下降段以步数预算退出, 平均停在物体上方 ~4.7cm, 指爪在物体
    顶端上方空合 (gsum≈0.004); (b) held 判定 ||obj-grip||<0.085 过松, 把
    "空夹但物体恰在指下" 误判为持物, 掩盖空抓; (c) 超时无条件松爪.
    修订: 下降以距离判据为主 (≤2.5cm) 步数预算为辅; 持物判定收紧为
    gsum<0.06 且 ||obj-grip||<0.055; 松爪仅发生在真实到位 (≤2.5cm),
    否则保持夹持到回合结束.
    """

    def held_tight(self, p):
        return bool(p["gstate"].sum() < 0.06 and
                    np.linalg.norm(p["obj"] - p["grip"]) < 0.055)

    def step(self, p, info, step):
        goal = p["goal"]
        goal_in_air = goal[2] > TABLE_Z + 0.05
        if self.phase == "init":
            self.phase, self.t = "align", 0
        if self.phase == "align":
            self.t += 1
            self.gripper_cmd = OPEN
            above = np.array([p["obj"][0], p["obj"][1], TABLE_Z + 0.14])
            xy_err = float(np.linalg.norm(above[:2] - p["grip"][:2]))
            if (xy_err < 0.015 and self.at(p, above, tol=0.02)) or self.t >= 9:
                self.phase, self.t = "descend", 0
            return self.move_to(p, above)
        if self.phase == "descend":
            self.t += 1
            self.gripper_cmd = OPEN
            target = p["obj"].copy()
            if self.at(p, target, tol=0.025) or self.t >= 8:
                self.phase, self.t = "close", 0
            return self.move_to(p, target, slow=0.8)
        if self.phase == "close":
            self.t += 1
            self.gripper_cmd = CLOSE
            if self.t >= 5:
                if self.held_tight(p):
                    self.phase, self.t = "lift", 0
                elif self.stash.setdefault("retry", 0) + 1 >= 2 or (50 - step) < 20:
                    self.stash["retry"] = 2
                    self.phase = "abort"      # 放弃, 不空跑
                else:
                    self.stash["retry"] += 1
                    self.last_debug["retries"] += 1
                    self.phase, self.t = "re_up", 0
            return np.array([0, 0, 0, CLOSE])
        if self.phase == "re_up":
            self.t += 1
            self.gripper_cmd = OPEN
            up = p["grip"] + [0, 0, 0.07]
            if self.t >= 3:
                self.phase, self.t = "align", 0
            return self.move_to(p, up)
        if self.phase == "lift":
            self.t += 1
            self.gripper_cmd = CLOSE
            if self.t >= 5:
                self.phase, self.t = "transport", 0
            return np.array([0, 0, 0.35, CLOSE])
        if self.phase == "transport":
            self.t += 1
            self.gripper_cmd = CLOSE
            tgt = goal + [0, 0, 0.03]
            if self.at(p, tgt, tol=0.015) or self.t >= 12:
                self.phase, self.t = ("hold" if goal_in_air else "place"), 0
            return self.move_to(p, tgt, slow=0.85)
        if self.phase == "hold":               # 空中目标: 保持到回合结束
            self.t += 1
            self.gripper_cmd = CLOSE
            return self.move_to(p, goal, slow=0.6)
        if self.phase == "place":
            self.t += 1
            self.gripper_cmd = CLOSE
            tgt = goal + [0, 0, 0.02]
            if self.at(p, tgt, tol=0.014):
                self.phase, self.t = "open", 0
            return self.move_to(p, tgt, slow=0.6)   # 不到位不松爪, 无时限
        if self.phase == "open":
            self.t += 1
            self.gripper_cmd = OPEN
            if self.t == 2:
                self.phase = "retreat"
            return np.array([0, 0, 0, OPEN])
        if self.phase == "retreat":
            self.t += 1
            self.gripper_cmd = OPEN
            return np.array([0, 0, 0.2, OPEN])
        self.gripper_cmd = OPEN
        return np.array([0, 0, 0, OPEN])


class CaPStateFB(BaseCaP):
    """RSI 衍生改进: 把 v2b 的开环相位机重构为纯状态反馈控制器 (无内部计时).

    每步仅由当前观测决定动作: 是 DAgger 的前提 (任意状态都能给出专家标签).
    行为逻辑与 v2b 一致: 对准->下降->夹取->运输->按目标类型放置/保持.
    """

    def step(self, p, info, step):
        goal = p["goal"]
        goal_in_air = goal[2] > TABLE_Z + 0.05
        holding_now = (p["gstate"].sum() < 0.06 and
                       np.linalg.norm(p["obj"] - p["grip"]) < 0.055)
        near_obj = np.linalg.norm(p["obj"] - p["grip"])
        if not holding_now:
            if near_obj < 0.03 and p["gstate"].sum() < 0.06:
                # 已闭合却没夹住 (空夹) -> 抬起重新对准
                self.gripper_cmd = OPEN
                return self.move_to(p, p["obj"] + [0, 0, 0.12])
            if near_obj < 0.028:
                self.gripper_cmd = CLOSE          # 到位即夹
                return np.array([0, 0, 0, CLOSE])
            # 否则: 悬停在物体上方, 垂直接近
            self.gripper_cmd = OPEN
            above = p["obj"] + [0, 0, 0.06]
            xy_err = np.linalg.norm(p["obj"][:2] - p["grip"][:2])
            if xy_err > 0.02 and p["grip"][2] < p["obj"][2] + 0.10:
                return self.move_to(p, above, slow=0.8)
            return self.move_to(p, p["obj"], slow=0.8)
        # 已持物
        self.gripper_cmd = CLOSE
        if goal_in_air:
            return self.move_to(p, goal, slow=0.7)
        place_t = goal + [0, 0, 0.02]
        if np.linalg.norm(place_t - p["grip"]) < 0.014:
            self.gripper_cmd = OPEN
            return np.array([0, 0, 0, OPEN])
        return self.move_to(p, place_t, slow=0.7)
