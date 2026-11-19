import numpy as np
from cap_policies import BaseCaP, held, OPEN, CLOSE

class Gen(BaseCaP):
    """针对 slip：闭合判定更严格，必须指间物体且两指开度和<0.05才认为 hold，降低未夹紧就提升导致的滑脱。"""
    def step(self, p, info, step):
        obj0 = self.stash.setdefault("obj0", p["obj"].copy())
        goal = p["goal"]
        if self.phase == "init":
            self.phase, self.t, self.hover = "hover", 0, obj0 + [0, 0, 0.10]
        if self.phase == "hover":
            self.t += 1
            self.gripper_cmd = OPEN
            self.stash["obj_sum"] = self.stash.get("obj_sum", np.zeros(3)) + p["obj"]
            self.stash["obj_cnt"] = self.stash.get("obj_cnt", 0) + 1
            obj0 = self.stash["obj_sum"] / self.stash["obj_cnt"]
            self.stash["obj0"] = obj0
            self.hover = obj0 + [0, 0, 0.10]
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
            hold = held(p) and p["gstate"].sum() < 0.05
            self.stash["held_cnt"] = max(0, self.stash.get("held_cnt", 0) + (1 if hold else -1))
            if (self.stash["held_cnt"] >= 8 and hold) or self.t >= 20:
                self.phase, self.t = "lift", 0
                self.stash["held_cnt"] = 0
            return np.array([0, 0, 0, CLOSE])
        if self.phase == "lift":
            self.t += 1
            self.gripper_cmd = CLOSE
            if self.at(p, self.hover) or self.t >= 25:
                self.phase, self.t, self.over = "over_goal", 0, goal + [0, 0, 0.08]
            return self.move_to(p, self.hover, slow=max(8.0, 40.0 - 3.0 * self.t))
        if self.phase == "over_goal":
            self.t += 1
            self.gripper_cmd = CLOSE
            if self.at(p, self.over) or self.t >= 12:
                self.phase, self.t, self.place_t = "place", 0, goal + [0, 0, 0.02]
            return self.move_to(p, self.over, slow=4.0)
        if self.phase == "place":
            self.t += 1
            self.gripper_cmd = CLOSE
            if self.at(p, self.place_t) or self.t >= 10:
                self.phase, self.t = "open", 0
            return self.move_to(p, self.place_t)
        if self.phase == "open":
            self.t += 1
            if p["goal"][2] > self.stash["obj0"][2] + 0.05:
                self.gripper_cmd = CLOSE
                return self.move_to(p, self.place_t)
            self.gripper_cmd = OPEN
            if self.t >= 3:
                self.phase = "done"
            return np.array([0, 0, 0, OPEN])
        self.gripper_cmd = OPEN
        return np.array([0, 0, 0, OPEN])
