"""先校准物理细节: 夹爪动作符号 / 指宽范围 / 成功是否提前终止 / 目标高度分布."""
import numpy as np
from common import make_env, parse_obs

env = make_env(seed=0)
obs, info = env.reset(seed=0)
p = parse_obs(obs)
print("obj start:", p["obj"], "goal:", p["goal"], "grip:", p["grip"])
print("gstate open:", p["gstate"], "sum", p["gstate"].sum())

for cmd in (+1.0, -1.0, +1.0):
    for i in range(5):
        obs, r, term, trunc, info = env.step(np.array([0, 0, 0, cmd]))
        p = parse_obs(obs)
    print(f"after cmd={cmd:+.0f}: gstate={p['gstate']} sum={p['gstate'].sum():.4f}")

# 抓一下: 移到物体上方再下降闭合
obs, info = env.reset(seed=0)
for i in range(60):
    p = parse_obs(obs)
    obj, grip = p["obj"], p["grip"]
    if i < 10:
        a = np.array([*np.clip(6 * (obj + [0, 0, 0.10] - grip), -1, 1), -1])
    elif i < 20:
        a = np.array([*np.clip(6 * (obj + [0, 0, 0.0] - grip), -1, 1), -1])
    else:
        a = np.array([0, 0, 0, 1])
    obs, r, term, trunc, info = env.step(a)
    if i in (19, 21, 25, 30, 35, 40):
        p = parse_obs(obs)
        held = p["gstate"].sum() < 0.075 and np.linalg.norm(p["obj"] - p["grip"]) < 0.08
        print(f"step {i}: gsum={p['gstate'].sum():.3f} obj={p['obj'].round(3)} "
              f"grip={p['grip'].round(3)} held={held} succ={info['is_success']} "
              f"term={term} obj_above_table={p['obj'][2]-0.4255:.3f}")

# 目标高度分布 (100 seeds)
in_air = 0
for i in range(100):
    obs, info = env.reset(seed=1234 + i)
    if obs["desired_goal"][2] > 0.4255 + 0.05:
        in_air += 1
env.close()
print(f"goal in air: {in_air}/100")
