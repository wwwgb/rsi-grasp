"""靠近物体就强制闭合 — 针对"噪声下夹爪判定抖动"。"""
import numpy as np
from cap_policies import CaPV2B, CLOSE


class Gen(CaPV2B):
    def step(self, p, info, step):
        a = np.asarray(super().step(p, info, step), dtype=float).copy()
        if np.linalg.norm(p["obj"] - p["grip"]) < 0.08 and step > 8:
            a[3] = CLOSE
        return a
