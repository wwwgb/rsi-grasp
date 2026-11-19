"""从 v2 专家采 200 条演示 (执行动作加噪扩大覆盖, 标签记干净动作)."""
import os
import numpy as np
from common import make_env, parse_obs
from cap_policies import CaPV2B as CaPV2

N = 200
SEED = 5000

if __name__ == "__main__":
    pol = CaPV2()
    obs_all, act_all, succ = [], [], 0
    for i in range(N):
        env = make_env(seed=SEED + i)
        obs, info = env.reset()
        rng = np.random.default_rng(SEED + i)
        done, step = False, 0
        while not done:
            x = np.concatenate([obs["observation"], obs["desired_goal"]])
            p = parse_obs(obs)
            clean = pol.act(p, info, step)
            noisy = np.clip(clean + rng.normal(0, 0.05, 4), -1, 1)
            obs_all.append(x)
            act_all.append(clean)          # 标签: 专家干净动作
            obs, r, term, trunc, info = env.step(noisy)
            step += 1
            done = term or trunc
        succ += int(info["is_success"])
        env.close()
    out = os.path.join(os.path.dirname(__file__), "demos")
    np.savez_compressed(os.path.join(out, "demos.npz"),
                        obs=np.array(obs_all), act=np.array(act_all))
    print(f"collected {len(obs_all)} transitions from {N} episodes, "
          f"expert rollouts (noisy exec) success {succ}/{N}, "
          f"saved demos/demos.npz")
