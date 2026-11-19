"""小位移死区 — 针对"末端在目标附近抖动"。"""
import numpy as np
from cap_policies import CaPV2B


class Gen(CaPV2B):
    def step(self, p, info, step):
        a = np.asarray(super().step(p, info, step), dtype=float).copy()
        a[:3] = np.where(np.abs(a[:3]) < 0.06, 0.0, a[:3])
        return a
