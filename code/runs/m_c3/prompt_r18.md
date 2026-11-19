# 任务
FetchPickAndPlace，7-DoF 机械臂，每回合最多 50 步。
观测含高斯噪声 σ=0.01（10mm 量级），所以**对单次读数的信任要降低**：
需要过滤、平均、或加迟滞的地方优先考虑。

动作 4 维: [dx, dy, dz, 夹爪], 前三维是末端增量（约 1.0 = 5cm），
夹爪 +1=张开, -1=闭合。成功判据: 回合结束时物体距目标 < 5cm。

# 观测字段 p
p["grip"]    末端位置 (3,)
p["obj"]     物体位置 (3,)
p["gstate"]  两指关节开度 (2,)  求和 < 0.075 视为闭合
p["goal"]    目标位置 (3,)

# 可用接口（基类 BaseCaP 已提供，不要重写）
self.K                   # P 增益, move_to 用它
self.move_to(p, target, slow=1.0)   -> 动作(4,)
self.at(p, target, tol=0.012)       -> bool
self.gripper_cmd         # 先赋值, move_to 会把它塞进第 4 维
self.phase, self.t, self.stash      # 状态机与临时存储
held(p)                  # 模块级函数: 闭合且物体在指间

# 当前实现
```python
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
```

# 本轮失败归因（dev 集，同一批种子）
dev 评测: 成功 3/100 (3%)
失败 97 例, 分为 3 簇:
- transport_fail: 75 例 (77%) | 目标悬空 35/75 | 前20步推移 1.6cm | 终距 23.0cm | 最高持物 3.7cm | 提示: 运输途中偏航: 目标被遮挡 / 没有闭环重读位姿 / 只做一次直线插值
- slip: 14 例 (14%) | 目标悬空 13/14 | 前20步推移 1.6cm | 终距 36.9cm | 最高持物 2.6cm | 提示: 抓起来又掉了: 运输速度过快 / 松爪时机过早 / 夹持力不足
- place_offset: 8 例 (8%) | 目标悬空 0/8 | 前20步推移 1.6cm | 终距 7.9cm | 最高持物 3.3cm | 提示: 放到位置附近但不达标: 终点容差太大 / 到位前就松爪 / 缺少最后微调
参照: 悬空目标 0/48, 桌面目标 3/52
归因假设: 优先修「transport_fail」, 它占失败的 77%。其余簇先不动, 避免一次改太多。

# 已经试过、被判定为无效或有害的改动（不要重复）
（无）

# 输出要求
只输出一个 ```python 代码块，内容是一个完整类：

```python
import numpy as np
from cap_policies import BaseCaP, held, OPEN, CLOSE

class Gen(BaseCaP):
    """一句话说明这次改了什么、针对哪个失败簇。"""
    def step(self, p, info, step):
        ...
```

硬性约束:
- 必须叫 Gen 且继承 BaseCaP
- 必须实现 step(self, p, info, step) 返回长度 4 的 np.ndarray，全部是有限值
- 只能 import numpy / math / cap_policies / common
- 不许读写文件、不许联网、不许 sleep、不许用随机数
- 不要用 self.t 之外的时间信息；step 从 0 开始，上限 50
