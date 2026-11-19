"""Shared evaluation harness — 所有方法共用同一协议.

协议要点:
- 同一组 100 个环境种子 (1234+i) → 配对比较 (paired comparison)
- Wilson 95% 置信区间
- 统一失败分类学 (failure taxonomy), 从每步日志自动判定
- 观测噪声探针: 评测时给观测加 N(0, sigma)
"""
import json
import os
import numpy as np
import gymnasium as gym
import gymnasium_robotics  # noqa: F401  registers Fetch envs

TABLE_Z = 0.4            # Fetch 桌面高度 (物体初始中心 z = 0.425, 半棱长 0.025)
GOAL_EPS = 0.05           # Fetch 成功阈值
N_EVAL = 100
SEED_BASE = 1234
RESULTS = os.path.join(os.path.dirname(__file__), "results")

# Fetch 25 维观测的固定切片
GRIP_POS = slice(0, 3)
OBJ_POS = slice(3, 6)
GRIPPER_STATE = slice(9, 11)   # 两指关节开度


def make_env(seed=None):
    try:
        env = gym.make("FetchPickAndPlace-v3", max_episode_steps=50)
    except gym.error.Error:
        env = gym.make("FetchPickAndPlace-v2", max_episode_steps=50)
    if seed is not None:
        env.reset(seed=seed)
        env.action_space.seed(seed)
    return env


def parse_obs(obs):
    o = obs["observation"]
    return dict(grip=o[GRIP_POS].copy(), obj=o[OBJ_POS].copy(),
                gstate=o[GRIPPER_STATE].copy(), goal=obs["desired_goal"].copy())


def wilson_ci(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / denom
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def classify_failure(traj):
    """从轨迹日志判失败簇: grasp_fail / slip / place_offset / transport_fail."""
    d_final = traj["final_obj_goal_dist"]
    if not traj["ever_held"]:
        return "grasp_fail"
    if not traj["held_at_end"]:
        return "slip"
    if d_final < 0.10:
        return "place_offset"
    return "transport_fail"


def holding(p):
    """闭合 且 物体在指间 (与 cap_policies.held 同一判定)."""
    return bool(p["gstate"].sum() < 0.075 and
                np.linalg.norm(p["obj"] - p["grip"]) < 0.085)


def evaluate(policy, n_episodes=N_EVAL, seed_base=SEED_BASE, obs_noise=0.0,
             tag="run", save=True, render_traj=False):
    """统一评测. policy.act(parsed, info, step) 或 policy.act_raw(raw_obs, info, step) -> action(4,)."""
    use_raw = hasattr(policy, "act_raw")
    succ = 0
    records = []
    for i in range(n_episodes):
        env = make_env(seed=seed_base + i)
        obs, info = env.reset()
        rng = np.random.default_rng(seed_base + i + 99991)
        traj = dict(obj_start=None, max_held_h=0.0, ever_held=False,
                    held_at_end=False, pushes=0, retries=0, steps=0)
        done, step = False, 0
        while not done:
            p = parse_obs(obs)
            if traj["obj_start"] is None:
                traj["obj_start"] = p["obj"].copy()
            if use_raw:
                act_obs = obs
                if obs_noise > 0:
                    act_obs = dict(obs)
                    act_obs["observation"] = obs["observation"] + rng.normal(0, obs_noise, 25)
                    act_obs["desired_goal"] = obs["desired_goal"] + rng.normal(0, obs_noise, 3)
                act = policy.act_raw(act_obs, info, step)
            else:
                if obs_noise > 0:
                    p = {k: (v + rng.normal(0, obs_noise, v.shape)).copy()
                         for k, v in p.items()}
                act = policy.act(p, info, step)
            obs, r, term, trunc, info = env.step(act)
            step += 1
            done = term or trunc
            p2 = parse_obs(obs)
            if traj["obj_start"] is None:
                traj["obj_start"] = p2["obj"].copy()
            else:
                disp = float(np.linalg.norm(p2["obj"] - traj["obj_start"]))
                traj["obj_disp_max"] = max(traj.get("obj_disp_max", 0.0), disp)
                if step <= 20:
                    traj["obj_disp_early"] = max(traj.get("obj_disp_early", 0.0), disp)
            if holding(p2):
                traj["ever_held"] = True
                traj["max_held_h"] = max(traj["max_held_h"], p2["obj"][2] - TABLE_Z)
                traj["held_at_end"] = True
            else:
                traj["held_at_end"] = False
        # 最终成功以环境判定为准
        s = int(info["is_success"])
        succ += s
        traj.pop("obj_start", None)          # numpy 数组, 不入库
        if hasattr(policy, "last_debug") and policy.last_debug:
            traj["retries"] = policy.last_debug.get("retries", 0)
        traj["final_obj_goal_dist"] = float(
            np.linalg.norm(obs["desired_goal"] - obs["achieved_goal"]))
        traj["steps"] = step
        traj["success"] = s
        traj["goal_in_air"] = bool(obs["desired_goal"][2] > TABLE_Z + 0.05)
        traj["cluster"] = "none" if s else classify_failure(traj)
        records.append(traj)
        env.close()

    lo, hi = wilson_ci(succ, n_episodes)
    clusters = {}
    for r in records:
        if r["cluster"] != "none":
            clusters[r["cluster"]] = clusters.get(r["cluster"], 0) + 1
    result = dict(tag=tag, success_rate=succ / n_episodes, n=n_episodes,
                  success=succ, ci=[round(lo, 4), round(hi, 4)],
                  ci_halfwidth=round((hi - lo) / 2, 4),
                  clusters=clusters,
                  n_goal_in_air=sum(r["goal_in_air"] for r in records),
                  succ_goal_in_air=sum(r["goal_in_air"] and r["success"] for r in records),
                  mean_final_dist=round(float(np.mean([r["final_obj_goal_dist"] for r in records])), 4))
    if save:
        os.makedirs(RESULTS, exist_ok=True)
        with open(os.path.join(RESULTS, f"{tag}.json"), "w") as f:
            json.dump(result, f, indent=2)
        with open(os.path.join(RESULTS, f"{tag}_episodes.json"), "w") as f:
            json.dump(records, f, indent=2, default=float)
    print(f"[{tag}] success {succ}/{n_episodes} = {succ/n_episodes:.2%} "
          f"(Wilson95% CI [{lo:.3f},{hi:.3f}]) clusters={clusters}")
    return result


def append_summary(tag, extra=None):
    """把一行结果追加到 summary 表, 供最终汇总."""
    path = os.path.join(RESULTS, "summary.csv")
    with open(os.path.join(RESULTS, f"{tag}.json")) as f:
        r = json.load(f)
    line = f"{tag},{r['success_rate']:.4f},{r['ci'][0]:.4f},{r['ci'][1]:.4f}"
    if extra:
        line += "," + ",".join(str(x) for x in extra)
    header = "tag,success_rate,ci_lo,ci_hi" + ("," + extra_header(extra) if extra else "")
    exists = os.path.exists(path)
    with open(path, "a") as f:
        if not exists:
            f.write(header + "\n")
        f.write(line + "\n")


def extra_header(extra):
    return ""


class RandomPolicy:
    """M0 下界."""
    def __init__(self):
        self.rng = np.random.default_rng(0)

    def act(self, parsed, info, step):
        return self.rng.uniform(-1, 1, 4)


class ScriptedPolicy:
    """基类: P 控制器原语 move_to / gripper, 子类写 phase 逻辑."""
    K = 6.0  # P 增益: action = clip(K * (target - grip), -1, 1), 1 unit = 5cm/step

    def __init__(self):
        self.reset()

    def reset(self):
        self.phase = "init"
        self.t = 0
        self.stash = {}

    def act(self, parsed, info, step):
        if step == 0:
            self.reset()
        return self.step(parsed, info, step)

    # ---- 原语 ----
    def move_to(self, parsed, target, tol=0.01, slow=1.0):
        delta = np.asarray(target) - parsed["grip"]
        a = np.clip(self.K * slow * delta, -1, 1)
        return np.array([a[0], a[1], a[2], self.gripper_cmd])

    def at(self, parsed, target, tol=0.012):
        return bool(np.linalg.norm(np.asarray(target) - parsed["grip"]) < tol)

    gripper_cmd = 0.0
