"""运输途中每 10 步松一次爪 — 针对"目标附近夹太紧"。"""
import numpy as np
from cap_policies import CaPV2B, OPEN


class Gen(CaPV2B):
    def step(self, p, info, step):
        a = np.asarray(super().step(p, info, step), dtype=float).copy()
        if step % 10 == 0 and step > 0:
            a[3] = OPEN
        return a
