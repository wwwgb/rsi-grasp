"""观测噪声探针: 评测时给观测加 N(0, sigma), 对比 CaP / BC / SAC 的感知鲁棒性."""
import os
import torch
from stable_baselines3 import SAC
from common import evaluate
from cap_policies import CaPV2B
from train_bc import BCPolicy

HERE = os.path.dirname(__file__)

for sigma in (0.005, 0.01):
    evaluate(CaPV2B(), obs_noise=sigma, tag=f"cap_v2b_noise{sigma}")

for name, path in (("bc_200demos", "bc_net.pt"), ("bc_dagger", "bc_net_dagger.pt")):
    net = torch.load(os.path.join(HERE, "results", path))
    for sigma in (0.005, 0.01):
        evaluate(BCPolicy(net), obs_noise=sigma, tag=f"{name}_noise{sigma}")

p = os.path.join(HERE, "results", "sac_seed0.zip")
if os.path.exists(p):

    class SACWrap:
        def __init__(self, m):
            self.model = m

        def act_raw(self, obs, info, step):
            a, _ = self.model.predict(obs, deterministic=True)
            return a

    model = SAC.load(p, device="cpu", env=make_env(seed=0))
    for sigma in (0.005, 0.01):
        evaluate(SACWrap(model), obs_noise=sigma, tag=f"sac_her_seed0_noise{sigma}")
else:
    print("(sac model not ready - probe skipped; rerun after SAC finishes)")
