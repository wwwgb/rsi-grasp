"""把一回合仿真录成 mp4 / GIF / 联系表，供复核与海报使用.

关键约束: 录像必须与打分时是**同一个回合**。
所以这里的 rollout 逐行复制 evalx 的观测噪声与动作序列, 并在结尾用
evalx.evaluate_records 复核一遍成败; 若不一致直接报错, 不出图。

用法
----
# 单个策略单回合
python record.py --policy CaPV0 --seed 2401 --out media/base_s2401

# 同一种子上对比两个策略(左=旧, 右=新), 这是最有说服力的一张
python record.py --policy outbox/v2_c4_r07.py --prev CaPV0 --seed 2401 --out media/c4r07_s2401
"""
import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile

os.environ.setdefault("MUJOCO_GL", "egl")

import numpy as np                      # noqa: E402
import mujoco                           # noqa: E402
from PIL import Image, ImageDraw, ImageFont   # noqa: E402

import config                           # noqa: E402
import common                           # noqa: E402
import evalx                            # noqa: E402

TABLE_Z = common.TABLE_Z
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


# ---------------------------------------------------------------- 策略装载
def load_policy(spec):
    """spec = cap_policies 里的类名, 或 outbox 下的 .py 路径."""
    import cap_policies
    if spec.endswith(".py"):
        # 候选源码按工程约定写 `class Gen(BaseCaP)`, 并可能直接用 np/OPEN/CLOSE,
        # 所以命名空间要以 cap_policies 的模块字典打底, 否则单独 exec 会 NameError.
        ns = dict(vars(cap_policies))
        ns["__name__"] = "rec_" + os.path.basename(spec)[:-3]
        src = open(spec).read()
        import ast
        names = [n.name for n in ast.walk(ast.parse(src))
                 if isinstance(n, ast.ClassDef)]
        exec(compile(src, spec, "exec"), ns)
        # 候选文件通常写 class Gen; 保留版源码是 class CaPV0(...), 所以按源码里
        # **定义过的类名**取, 不硬性要求叫 Gen
        cls = None
        if "Gen" in names and "Gen" in ns:
            cls = ns["Gen"]
        else:
            cands = [ns[k] for k in names if k in ns
                     and isinstance(ns[k], type) and hasattr(ns[k], "act")]
            if cands:
                cls = cands[-1]
        if cls is None:
            raise SystemExit(f"{spec} 里没有可用的策略类")
        return cls(), os.path.basename(spec)[:-3]
    if hasattr(cap_policies, spec):
        return getattr(cap_policies, spec)(), spec
    raise SystemExit(f"找不到策略 {spec}")


# ---------------------------------------------------------------- 相机
def make_camera(model, data, mode="track"):
    cam = mujoco.MjvCamera()
    mujoco.mjv_defaultCamera(cam)
    cam.azimuth, cam.elevation = 150, -30
    cam.distance = 0.85
    cam.lookat[:] = [1.30, 0.75, 0.42]
    return cam


def aim_camera(cam, data, mode="track"):
    """把镜头对准物体与目标的中点, 距离随两者间距自适应 —— 否则物体只有几十像素."""
    try:
        o = np.array(data.site("object0").xpos)
        g = np.array(data.site("target0").xpos)
    except Exception:
        return
    mid = 0.5 * (o + g)
    cam.lookat[:] = [1.35, 0.75, max(0.55, mid[2])]
    span = float(np.linalg.norm(o - g))
    cam.distance = float(np.clip(1.45 + 0.3 * span, 1.40, 1.70))


# ---------------------------------------------------------------- rollout
def rollout(policy, seed, noise=config.OBS_NOISE, size=(480, 360), every=1,
            with_frames=True, tag="", track=False):
    """跑一回合并记录帧. 返回 (frames, traj, meta). 与 evalx 逐行同构."""
    env = common.make_env(seed=seed)
    obs, info = env.reset()
    rng = np.random.default_rng(seed + 99991)
    u = env.unwrapped if hasattr(env, "unwrapped") else env
    cam = make_camera(u.model, u.data)
    aim_camera(cam, u.data)        # 只在开局取一次机位: 对比视频左右两侧才可比
    renderer = mujoco.Renderer(u.model, height=size[1], width=size[0]) if with_frames else None

    def grab():
        if track:
            aim_camera(cam, u.data)
        renderer.update_scene(u.data, camera=cam)
        return renderer.render().copy()

    frames = [grab()] if with_frames else []
    dists = [float(np.linalg.norm(obs["desired_goal"] - obs["achieved_goal"]))] if with_frames else []
    use_raw = hasattr(policy, "act_raw")
    traj = dict(seed=seed, max_held_h=0.0, ever_held=False, held_at_end=False,
                obj_disp_max=0.0, obj_disp_early=0.0, steps=0)
    err, step, done = None, 0, False
    try:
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
                traj["max_held_h"] = max(traj["max_held_h"], p2["obj"][2] - TABLE_Z)
                traj["held_at_end"] = True
            else:
                traj["held_at_end"] = False
            if with_frames and (step % every == 0 or done):
                frames.append(grab())
                dists.append(float(np.linalg.norm(obs["desired_goal"] - obs["achieved_goal"])))
    except Exception as e:
        err = f"{type(e).__name__}: {e}"
    try:
        traj["success"] = int(info["is_success"]) if err is None else 0
        traj["final_obj_goal_dist"] = float(
            np.linalg.norm(obs["desired_goal"] - obs["achieved_goal"]))
        traj["goal_in_air"] = bool(obs["desired_goal"][2] > TABLE_Z + 0.05)
    except Exception:
        traj["success"], traj["final_obj_goal_dist"], traj["goal_in_air"] = 0, float("nan"), False
    traj["steps"] = step if err is None else -1
    traj["cluster"] = ("policy_error" if err else
                       "none" if traj["success"] else evalx._classify(traj))
    env.close()
    if renderer is not None and hasattr(renderer, "close"):
        renderer.close()
    meta = dict(policy=tag, seed=seed, success=traj["success"],
                final_dist=round(traj["final_obj_goal_dist"], 3),
                cluster=traj["cluster"], steps=traj["steps"], error=err)
    return frames, traj, meta, dists


# ---------------------------------------------------------------- 画面处理
def _font(size, bold=False):
    for p in ((FONT_BOLD if bold else FONT_PATH), FONT_PATH):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def annotate(img, lines, bar=True, foot=None):
    """左上角贴标签: 第一行粗体(成功/失败), 其余小字."""
    im = Image.fromarray(img).convert("RGB")
    d = ImageDraw.Draw(im)
    pad, f1, f2 = 8, _font(19, True), _font(15)
    y = pad
    if bar:
        d.rectangle([0, 0, im.width, 8 + 24 * len(lines)], fill=(0, 0, 0))
    for i, t in enumerate(lines):
        d.text((pad, y), t, font=f1 if i == 0 else f2, fill=(255, 255, 255))
        y += 24 if i == 0 else 20
    if foot:
        d.rectangle([0, im.height - 26, im.width, im.height], fill=(0, 0, 0))
        d.text((pad, im.height - 22), foot, font=_font(15), fill=(255, 235, 120))
    return np.asarray(im)


def storyboard(frames, out, k=8, cols=4, size=(480, 360), header=None, crop=58,
               show_t=True):
    """挑几帧做故事板(带 t= 标注) —— 复核和海报比 50 张缩略图好用.

    crop 用来切掉每帧左上角的状态条: 故事板只在顶部保留一条 header.
    """
    idx = np.linspace(0, len(frames) - 1, min(k, len(frames))).round().astype(int)
    rows = (len(idx) + cols - 1) // cols
    w, h = size
    cap_h = 22 if show_t else 0
    head_h = 26 if header else 0
    board = Image.new("RGB", (cols * w, head_h + rows * (h + cap_h)), (16, 16, 16))
    d = ImageDraw.Draw(board)
    f = _font(15, True)
    if header:
        d.text((10, 4), header, font=_font(16, True), fill=(240, 240, 240))
    for j, i in enumerate(idx):
        t = frames[i][crop:] if crop else frames[i]
        tile = Image.fromarray(t).resize((w, h))
        x, y = (j % cols) * w, head_h + (j // cols) * (h + cap_h)
        if show_t:
            d.text((x + 8, y + 3), f"t = {i:02d} / {len(frames) - 1}", font=f, fill=(210, 210, 210))
        board.paste(tile, (x, y + cap_h))
    board.save(out)
    return out


def contact_sheet(frames, out, cols=10, scale=1.0, crop=0):
    n = len(frames)
    cols = min(cols, n)
    rows = (n + cols - 1) // cols
    frames = [f[crop:] for f in frames]
    h, w = frames[0].shape[:2]
    if scale != 1.0:
        h, w = int(h * scale), int(w * scale)
    sheet = Image.new("RGB", (cols * w, rows * h), (18, 18, 18))
    for i, f in enumerate(frames):
        im = Image.fromarray(f).resize((w, h))
        sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    sheet.save(out)
    return out


def encode_mp4(frames, out, fps=20):
    """用 gstreamer(x264enc) 把帧序列写成 mp4; 失败时退化写 GIF.

    注意: 帧与输出都必须落在工作区目录内 —— 这台机器的沙箱不允许该二进制写 /tmp
    (filesink "Failed to start"), 所以临时目录跟输出放在一起, 不用 tempfile。
    """
    out = os.path.abspath(out)
    # 帧目录固定复用: 这台机器对批量删除有拦截, 所以**不删目录**, 只覆盖写文件.
    # stop-index 会限定读取帧数, 因此上一次残留的多余帧不会被读进这一条视频.
    tmp = os.path.join(config.HERE, "runs", "_media_frames")
    os.makedirs(tmp, exist_ok=True)
    try:
        for i, f in enumerate(frames):
            Image.fromarray(f).save(os.path.join(tmp, f"f{i:04d}.png"))
        n = len(frames)
        # 整条管道交给 shell 解析: gst-launch 直接在 argv 里传 caps 会被解析器误判
        pipeline = (
            f'gst-launch-1.0 -q -e multifilesrc location={tmp}/f%04d.png '
            f'start-index=0 stop-index={n - 1} caps="image/png,framerate={fps}/1" '
            '! pngdec ! videoconvert ! video/x-raw,format=I420 '
            '! x264enc tune=zerolatency speed-preset=medium bitrate=6000 key-int-max=10 '
            '! video/x-h264,stream-format=avc,alignment=au '
            f'! mp4mux ! filesink location={out}'
        )
        r = subprocess.run(["bash", "-lc", pipeline], capture_output=True, text=True)
        if r.returncode != 0 or not os.path.exists(out):
            raise RuntimeError(r.stderr[-300:])
    except Exception as e:
        gif = os.path.splitext(out)[0] + ".gif"
        import imageio
        imageio.mimsave(gif, frames, duration=1.0 / fps)
        print(f"  mp4 编码失败({e}); 已写 GIF: {gif}")
        return gif
    finally:
        pass
    return out


def hstack(a, b, gap=4):
    h = min(a.shape[0], b.shape[0])
    a2 = a[:h] if a.shape[0] >= h else np.pad(a, ((0, h - a.shape[0]), (0, 0), (0, 0)))
    b2 = b[:h] if b.shape[0] >= h else np.pad(b, ((0, h - b.shape[0]), (0, 0), (0, 0)))
    sep = np.full((h, gap, 3), 40, np.uint8)
    return np.concatenate([a2[:, :a2.shape[1]], sep, b2], axis=1)


# ---------------------------------------------------------------- 主流程
def record_one(policy_spec, seed, out_dir, size, fps, every, noise, prev_spec=None,
               verify=True):
    os.makedirs(out_dir, exist_ok=True)
    pol, name = load_policy(policy_spec)
    frames, traj, meta, dists = rollout(pol, seed, noise, size, every, tag=name)

    if verify:
        ref = evalx.evaluate_records(load_policy(policy_spec)[0], [seed], noise=noise)[0]
        if int(ref["success"]) != traj["success"]:
            raise SystemExit(
                f"录像回合与打分不一致: rec={traj['success']} eval={ref['success']} "
                f"(seed {seed}) —— 拒绝出图")

    status = "SUCCESS" if traj["success"] else f"FAIL  d={traj['final_obj_goal_dist']:.2f}m"
    tag1 = f"{name}  seed {seed}  {status}"
    tag2 = f"t={traj['steps']} steps  cluster={traj['cluster']}  noise={noise}"
    def stamp(fs, ds, ok):
        out = []
        for i, (f, dd) in enumerate(zip(fs, ds)):
            foot = f"t={i:02d}   |object-goal| = {dd * 100:4.1f} cm"
            out.append(annotate(f, [tag1, tag2], foot=foot))
        return out

    frames = stamp(frames, dists, bool(traj["success"]))

    clips = []
    if prev_spec:
        prev_pol, prev_name = load_policy(prev_spec)
        pf, ptraj, _, pdists = rollout(prev_pol, seed, noise, size, every, tag=prev_name)
        if verify:
            ref = evalx.evaluate_records(load_policy(prev_spec)[0], [seed], noise=noise)[0]
            if int(ref["success"]) != ptraj["success"]:
                raise SystemExit("旧策略录像与打分不一致, 拒绝出图")
        st = "SUCCESS" if ptraj["success"] else f"FAIL  d={ptraj['final_obj_goal_dist']:.2f}m"
        pf = [annotate(f, [f"BEFORE  {prev_name}  seed {seed}  {st}",
                           f"t={ptraj['steps']} steps  cluster={ptraj['cluster']}",
                           ],
                       foot=f"t={i:02d}   |object-goal| = {dd * 100:4.1f} cm")
              for i, (f, dd) in enumerate(zip(pf, pdists))]
        m = min(len(frames), len(pf))
        both = [hstack(pf[i], frames[i]) for i in range(m)]
        mp4 = encode_mp4(both, os.path.join(out_dir, "compare.mp4"), fps)
        contact_sheet(both, os.path.join(out_dir, "compare_sheet.png"),
                      cols=5, scale=0.7, crop=58)
        storyboard(both, os.path.join(out_dir, "compare_storyboard.png"),
                   k=8, cols=2, size=(both[0].shape[1], both[0].shape[0] - 58),
                   header=f"BEFORE {prev_name} (left, {'SUCCESS' if ptraj['success'] else 'FAIL'})"
                          f"   vs   AFTER {name} (right, {'SUCCESS' if traj['success'] else 'FAIL'})"
                          f"   seed {seed}", crop=58, show_t=False)
        clips.append(mp4)

    mp4 = encode_mp4(frames, os.path.join(out_dir, "episode.mp4"), fps)
    contact_sheet(frames, os.path.join(out_dir, "contact_sheet.png"),
                  cols=10, scale=0.6, crop=58)
    storyboard(frames, os.path.join(out_dir, "storyboard.png"), k=8, cols=4, size=size,
               header=f"{name}   seed {seed}   {status}", crop=58, show_t=False)
    clips.append(mp4)
    with open(os.path.join(out_dir, "meta.json"), "w") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)
    print(f"-> {out_dir}  {meta}")
    return meta, clips


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--policy", required=True, help="类名(CaPV0) 或 outbox/*.py 路径")
    ap.add_argument("--prev", default=None, help="对照策略(左), 同一种子")
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--size", default="480x360")
    ap.add_argument("--fps", type=int, default=20)
    ap.add_argument("--every", type=int, default=1)
    ap.add_argument("--noise", type=float, default=config.OBS_NOISE)
    ap.add_argument("--no-verify", action="store_true")
    a = ap.parse_args()
    w, h = (int(x) for x in a.size.lower().split("x"))
    record_one(a.policy, a.seed, a.out, (w, h), a.fps, a.every, a.noise,
               prev_spec=a.prev, verify=not a.no_verify)


if __name__ == "__main__":
    main()
