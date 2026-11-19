"""整体提速 40% — 针对"50 步不够用"。"""
import numpy as np
from cap_policies import CaPV2B


class Gen(CaPV2B):
    def step(self, p, info, step):
        a = np.asarray(super().step(p, info, step), dtype=float).copy()
        a[:3] *= 1.4
        return a
