"""M4: SAC + HER (SB3), 固定预算 3e5 步, 每 2.5e4 步在 25 个固定种子上测成功率 (学习曲线).

用法: python3 train_sac.py <seed>
"""
import os
import sys
import json
import numpy as np
import torch
from stable_baselines3 import SAC
from stable_baselines3 import HerReplayBuffer
from common import make_env, evaluate

HERE = os.path.dirname(__file__)
TOTAL = int(os.environ.get("SAC_STEPS", "200000"))


class SACWrap:
    def __init__(self, model):
        self.model = model

    def act_raw(self, obs, info, step):
        a, _ = self.model.predict(obs, deterministic=True)
        return a


def quick_curve_eval(model, step, seed, log):
    r = evaluate(SACWrap(model), n_episodes=25, seed_base=777, save=False, tag="tmp")
    log.append(dict(step=step, success=r["success_rate"]))
    print(f"[sac seed{seed}] step {step:>7}  success25 {r['success_rate']:.2%}", flush=True)
    with open(os.path.join(HERE, "results", f"sac_seed{seed}_curve.json"), "w") as f:
        json.dump(log, f)


def main():
    seed = int(sys.argv[1])
    torch.set_num_threads(4)
    env = make_env(seed=seed)
    model = SAC(
        "MultiInputPolicy", env,
        replay_buffer_class=HerReplayBuffer,
        replay_buffer_kwargs=dict(
            n_sampled_goal=4, goal_selection_strategy="future"),
        batch_size=1024, gamma=0.95, tau=0.05, learning_rate=1e-3,
        buffer_size=int(1e6), learning_starts=2000,
        train_freq=1, gradient_steps=1,
        policy_kwargs=dict(net_arch=[256, 256]),
        device="cuda" if torch.cuda.is_available() else "cpu",
        seed=seed, verbose=0)
    log = []
    CB = 20000
    for chunk in range(TOTAL // CB):
        model.learn(total_timesteps=CB, reset_num_timesteps=False,
                    progress_bar=False)
        quick_curve_eval(model, (chunk + 1) * CB, seed, log)
    model.save(os.path.join(HERE, "results", f"sac_seed{seed}"))
    evaluate(SACWrap(model), tag=f"sac_her_seed{seed}")


if __name__ == "__main__":
    main()
