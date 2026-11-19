import numpy as np
from cap_policies import BaseCaP, held, OPEN, CLOSE

class Gen(BaseCaP):
    """针对 slip 簇，将 lift 阶段固定快速上拉改为慢速 move_to，降低运输途中滑落风险。"""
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
            if self.t == 1:
                # 以当前末端位置为基准，缓慢提升，避免固定大增量猛拉导致物体滑落
                self.lift_target = p["grip"] + [0, 0, 0.10]
            if self.at(p, self.lift_target) or self.t >= 8:
                self.phase, self.t, self.over = "over_goal", 0, goal + [0, 0, 0.08]
            return self.move_to(p, self.lift_target, slow=0.3)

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
