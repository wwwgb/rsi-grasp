"""整体降速 30% — 针对"运输过快导致滑落"。"""
import numpy as np
from cap_policies import CaPV2B


class Gen(CaPV2B):
    def step(self, p, info, step):
        a = np.asarray(super().step(p, info, step), dtype=float).copy()
        a[:3] *= 0.7
        return a
