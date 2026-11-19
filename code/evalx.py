"""评测执行器: 与旧 rsi_lab/common.py::evaluate 逐行同构, 只改两处.

改动 1: 接受任意 seeds 列表 (旧的只接受 seed_base + 0..n-1), 便于密封切分.
改动 2: 返回逐回合记录 (旧的只在 save=True 时落盘), 因为门控需要配对向量.
噪声 RNG 仍是 default_rng(seed + 99991), 与旧的 seed_base+i+99991 完全一致,
因此旧数字可被逐位复现 —— 见 tests/test_protocol.py.

策略抛异常不重试, 直接记为一次失败 (cluster="policy_error"). 这是协议的一部分:
线上失败的补丁不该因为"重试一次就好了"而被洗白.
"""
import numpy as np

import config
import common


def evaluate_records(policy, seeds, noise=config.OBS_NOISE, tag="run", verbose=False):
    use_raw = hasattr(policy, "act_raw")
    records = []
    for s in seeds:
        env = common.make_env(seed=s)
        obs, info = env.reset()
        rng = np.random.default_rng(s + 99991)
        traj = dict(seed=s, max_held_h=0.0, ever_held=False, held_at_end=False,
                    obj_disp_max=0.0, obj_disp_early=0.0, steps=0)
        err = None
        try:
            done, step = False, 0
            while not done:
                p = common.parse_obs(obs)
                if use_raw:
                    act_obs = obs
                    if noise > 0:
                        act_obs = dict(obs)
                        act_obs["observation"] = obs["observation"] + rng.normal(0, noise, 25)
                        act_obs["desired_goal"] = obs["desired_goal"] + rng.normal(0, noise, 3)
                    act = policy.act_raw(act_obs, info, step)
                else:
                    if noise > 0:
                        p = {k: (v + rng.normal(0, noise, v.shape)).copy() for k, v in p.items()}
                    act = policy.act(p, info, step)
                act = np.asarray(act, dtype=float).reshape(-1)
                if act.shape[0] != 4 or not np.all(np.isfinite(act)):
                    raise ValueError(f"bad action {act}")
                obs, r, term, trunc, info = env.step(act)
                step += 1
                done = bool(term or trunc)
                p2 = common.parse_obs(obs)
                disp = float(np.linalg.norm(p2["obj"] - p["obj"]))
                traj["obj_disp_max"] = max(traj["obj_disp_max"], disp)
                if step <= 20:
                    traj["obj_disp_early"] += disp / 20.0
                if common.holding(p2):
                    traj["ever_held"] = True
                    traj["max_held_h"] = max(traj["max_held_h"], p2["obj"][2] - common.TABLE_Z)
                    traj["held_at_end"] = True
                else:
                    traj["held_at_end"] = False
        except Exception as e:                      # 策略崩了 = 一次失败, 不重试
            err = f"{type(e).__name__}: {e}"
        try:
            traj["success"] = int(info["is_success"]) if err is None else 0
            traj["final_obj_goal_dist"] = float(
                np.linalg.norm(obs["desired_goal"] - obs["achieved_goal"]))
            traj["goal_in_air"] = bool(obs["desired_goal"][2] > common.TABLE_Z + 0.05)
        except Exception:
            traj["success"] = 0
            traj["final_obj_goal_dist"] = float("nan")
            traj["goal_in_air"] = False
        traj["steps"] = step if err is None else -1
        if hasattr(policy, "last_debug") and policy.last_debug:
            traj["retries"] = policy.last_debug.get("retries", 0)
        if err is not None:
            traj["cluster"] = "policy_error"
            traj["error"] = err
        elif traj["success"]:
            traj["cluster"] = "none"
        else:
            traj["cluster"] = _classify(traj)
        if verbose and err:
            print(f"   [seed {s}] {err}")
        records.append(traj)
        env.close()
    return records


def _classify(traj):
    """与 common.classify_failure 同构, 但独立实现一次以便逐位对比.

    注意: 这里读 ever_held / held_at_end, 与致病谓词同源 —— 旧实验踩过这个坑.
    本项目的失败簇分析会额外用 sealed 侧的断言族做交叉校验 (见 attribute.py).
    """
    if not traj["ever_held"]:
        return "grasp_fail"
    if not traj["held_at_end"]:
        return "slip"
    if traj["final_obj_goal_dist"] < 0.10:
        return "place_offset"
    return "transport_fail"


def success_vector(records):
    return [int(r["success"]) for r in records]
