"""动作低通滤波 — 针对"噪声下抖动导致抓不稳"。"""
import numpy as np
from cap_policies import BaseCaP, CaPV2B


class Gen(CaPV2B):
    def __init__(self):
        super().__init__()
        self._prev = None

    def step(self, p, info, step):
        a = np.asarray(super().step(p, info, step), dtype=float)
        if self._prev is None:
            self._prev = a.copy()
        self._prev = 0.5 * self._prev + 0.5 * a
        return self._prev
