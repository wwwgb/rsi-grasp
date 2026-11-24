import numpy as np
from cap_policies import BaseCaP, held, OPEN, CLOSE

class Gen(BaseCaP):
    """LLM 首版. 朴素点 (评测后由失败日志确认):
    - 物体位姿只在开局读一次, 后续用过期坐标
    - 固定节拍, 无抓取确认, 无重试
    - 运输段竖直猛拉, 易滑落
    - 末尾无条件松爪 (空中目标必然掉落)
    本轮改动: 升举/平移减速, 且悬空目标全程保持夹持 (修 slip 簇).
    """

    def step(self, p, info, step):
        obj0 = self.stash.setdefault("obj0", p["obj"].copy())
        goal = p["goal"]
        airborne = goal[2] > 0.06          # 悬空目标: 松爪=必掉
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
            if self.t >= 6:
                self.phase, self.t, self.over = "over_goal", 0, goal + [0, 0, 0.08]
            return self.move_to(p, p["grip"] + [0, 0, 0.02], slow=0.6)
        if self.phase == "over_goal":
            self.t += 1
            self.gripper_cmd = CLOSE
            if self.at(p, self.over) or self.t >= 12:
                self.phase, self.t, self.place_t = "place", 0, goal + [0, 0, 0.02]
            return self.move_to(p, self.over, slow=0.6)
        if self.phase == "place":
            self.t += 1
            self.gripper_cmd = CLOSE
            if self.t >= 4:
                self.phase, self.t = "open", 0
            return self.move_to(p, self.place_t)
        if self.phase == "open":
            self.t += 1
            self.gripper_cmd = CLOSE if airborne else OPEN
            if self.t >= 3:
                self.phase = "done"
            return np.array([0, 0, 0, self.gripper_cmd])
        self.gripper_cmd = CLOSE if airborne else OPEN
        return np.array([0, 0, 0, self.gripper_cmd])
