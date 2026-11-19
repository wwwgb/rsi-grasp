"""竖直方向阻尼 — 针对"上下过冲"。"""
import numpy as np
from cap_policies import CaPV2B


class Gen(CaPV2B):
    def step(self, p, info, step):
        a = np.asarray(super().step(p, info, step), dtype=float).copy()
        a[2] *= 0.55
        return a
