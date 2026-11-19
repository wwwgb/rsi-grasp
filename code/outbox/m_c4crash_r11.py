import numpy as np
from cap_policies import BaseCaP, held, OPEN, CLOSE

class Gen(BaseCaP):
    """针对 slip：hover 期间对物体位置做 EMA，提高下降/悬停余量，避免噪声导致抓取前推移。"""
    def step(self, p, info, step):
        obj0 = self.stash.setdefault("obj0", p["obj"].copy())
        goal = p["goal"]
        if self.phase == "init":
            self.phase, self.t, self.hover = "hover", 0, obj0 + [0, 0, 0.10]
        if self.phase == "hover":
            self.t += 1
            self.gripper_cmd = OPEN
            # 对初始物体位置做滑动平均，降低单次噪声对下降点的影响
            self.stash["obj0"] = 0.55 * self.stash["obj0"] + 0.45 * p["obj"]
            self.hover = self.stash["obj0"] + [0, 0, 0.15]
            if self.at(p, self.hover) or self.t >= 12:
                self.phase, self.t, self.target = "descend", 0, self.stash["obj0"] + [0, 0, 0.05]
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
            if self.t >= 8:
                self.stash["held_count"] = (self.stash.get("held_count", 0) + 1) if held(p) else 0
                if self.stash["held_count"] >= 2 or self.t >= 10:
                    self.phase, self.t = "lift", 0
            return np.array([0, 0, 0, CLOSE])
        if self.phase == "lift":
            self.t += 1
            self.gripper_cmd = CLOSE
            if self.t >= 8:
                self.phase, self.t, self.over = "over_goal", 0, goal + [0, 0, 0.08]
            return np.array([0, 0, 0.05, CLOSE])
        if self.phase == "over_goal":
            self.t += 1
            self.gripper_cmd = CLOSE
            if self.at(p, self.over) or self.t >= 12:
                self.phase, self.t, self.place_t = "place", 0, goal + [0, 0, 0.02]
            return self.move_to(p, self.over, slow=0.25)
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
