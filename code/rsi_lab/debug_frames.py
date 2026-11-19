"""直接查 MuJoCo 内部位姿 vs 观测值, 搞清坐标系与可达空间."""
import numpy as np
from common import make_env, parse_obs

env = make_env(seed=0)
obs, info = env.reset(seed=0)
u = env.unwrapped
d = u.model, u.data

print("obs[0:3] grip :", obs["observation"][0:3])
print("obs[3:6] obj  :", obs["observation"][3:6])
print("goal          :", obs["desired_goal"])
print("site robot0:grip:", u.data.site("robot0:grip").xpos)
print("body object0  :", u.data.body("object0").xpos)
for name in ("table0", "table"):
    try:
        bid = u.model.body(name).id
        print(f"body {name} pos:", u.data.xpos[bid])
    except Exception as e:
        pass
# 找桌面对应 geom
for i in range(u.model.ngeom):
    nm = u.model.geom(i).name or ""
    if "table" in nm:
        print(f"geom {nm}: xpos={u.data.geom(i).xpos} size={u.model.geom(i).size}")

# 一直向下压, 看夹爪能达到的最低 z
zmin = 10
for i in range(50):
    obs, r, term, trunc, info = env.step(np.array([0, 0, -1, -0.05]))
    g = obs["observation"][0:3]
    zmin = min(zmin, g[2])
print("after 50 down steps: grip z =", g[2].round(4), " zmin =", round(zmin, 4),
      " obj:", obs["observation"][3:6].round(4))

# 目标高度分布 (真实坐标下)
zs = []
for i in range(100):
    o, _ = env.reset(seed=1234 + i)
    zs.append(o["desired_goal"][2])
zs = np.array(zs)
print(f"goal z: min {zs.min():.3f} max {zs.max():.3f} mean {zs.mean():.3f}; "
      f">0.05m: {(zs > 0.05).mean():.0%}; >0.42: {(zs > 0.42).mean():.0%}")
