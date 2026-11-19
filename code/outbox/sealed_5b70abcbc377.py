import numpy as np
from cap_policies import BaseCaP, held, OPEN, CLOSE

class Gen(BaseCaP):
    """针对 transport_fail：在 over_goal 阶段对夹爪-物体水平偏移做指数滑动平均，用滤波后的偏移计算末端目标，减少运输偏航。"""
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
            if held(p):
                self.stash["held_count"] = self.stash.get("held_count", 0) + 1
            else:
                self.stash["held_count"] = max(0, self.stash.get("held_count", 0) - 1)
            if self.stash["held_count"] >= 10 or self.t >= 20:
                self.phase, self.t = "lift", 0
            return np.array([0, 0, 0, CLOSE])

        if self.phase == "lift":
            self.t += 1
            self.gripper_cmd = CLOSE
            if self.t == 1:
                self.lift_target = p["grip"] + [0, 0, 0.10]
            if self.at(p, self.lift_target) or self.t >= 16:
                self.phase, self.t = "over_goal", 0
            return self.move_to(p, self.lift_target, slow=0.04)

        if self.phase == "over_goal":
            self.t += 1
            self.gripper_cmd = CLOSE
            # 水平闭环：对夹爪-物体水平偏移做低通滤波，降低单次观测噪声/遮挡造成的目标抖动
            offset = p["grip"][:2] - p["obj"][:2]
            if self.t == 1:
                self.stash["offset_avg"] = offset
            else:
                self.stash["offset_avg"] = 0.6 * self.stash["offset_avg"] + 0.4 * offset
            ee_target = p["grip"].copy()
            ee_target[:2] = goal[:2] + self.stash["offset_avg"]
            ee_target[2] = goal[2] + 0.08
            if self.at(p, ee_target) or self.t >= 12:
                self.phase, self.t, self.place_t = "place", 0, goal + [0, 0, 0.02]
            return self.move_to(p, ee_target, slow=0.04)

        if self.phase == "place":
            self.t += 1
            self.gripper_cmd = CLOSE
            if self.t >= 4:
                self.phase, self.t = "open", 0
            return self.move_to(p, self.place_t)

        if self.phase == "open":
            self.t += 1
            self.gripper_cmd = CLOSE
            return np.array([0, 0, 0, CLOSE])

        self.gripper_cmd = OPEN
        return np.array([0, 0, 0, OPEN])
