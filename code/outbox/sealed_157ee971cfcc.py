import numpy as np
from cap_policies import BaseCaP, held, OPEN, CLOSE

class Gen(BaseCaP):
    """针对 slip：下降阶段等待到达目标再闭合，避免未到位就抓取导致夹持不稳。"""
    def step(self, p, info, step):
        obj0 = self.stash.setdefault("obj0", p["obj"].copy())
        goal = p["goal"]
        if self.phase == "init":
            obs = self.stash.setdefault("obj_obs", [])
            obs.append(p["obj"].copy())
            self.gripper_cmd = OPEN
            if len(obs) < 3:
                return np.array([0, 0, 0, OPEN])
            obj0 = np.mean(obs, axis=0)
            self.stash["obj0"] = obj0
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
            if self.at(p, self.target) or self.t >= 10:
                self.phase, self.t = "close", 0
            return self.move_to(p, self.target)
        if self.phase == "close":
            self.t += 1
            self.gripper_cmd = CLOSE
            held_cnt = self.stash.get("held_cnt", 0)
            held_cnt = held_cnt + 1 if held(p) else max(0, held_cnt - 1)
            self.stash["held_cnt"] = held_cnt
            if (self.t >= 8 and held_cnt >= 6) or self.t >= 14:
                self.phase, self.t = "lift", 0
            return np.array([0, 0, 0, CLOSE])
        if self.phase == "lift":
            self.t += 1
            self.gripper_cmd = CLOSE
            lift_target = self.stash.setdefault("lift_target", obj0 + [0, 0, 0.10])
            if self.at(p, lift_target) or self.t >= 10:
                self.phase, self.t, self.over = "over_goal", 0, goal + [0, 0, 0.08]
            return self.move_to(p, lift_target, slow=0.2)
        if self.phase == "over_goal":
            self.t += 1
            self.gripper_cmd = CLOSE
            if self.at(p, self.over) or self.t >= 12:
                self.phase, self.t, self.place_t = "place", 0, goal + [0, 0, 0.02]
            return self.move_to(p, self.over, slow=0.5)
        if self.phase == "place":
            self.t += 1
            self.gripper_cmd = CLOSE
            if self.at(p, self.place_t) or self.t >= 9:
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
