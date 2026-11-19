"""把模型给的源码变成可评测的策略对象, 并在全量评测前做冒烟.

为什么不打 patch: 405 行的文件上做 unified diff 极其脆弱 (行号漂移/上下文不匹配).
这里要求模型输出**完整的一个类**, 我们写成新文件再 import — 失败模式少一半.

三道闸:
1. 语法 (ast.parse + compile)
2. 接口 (必须有 class Gen, 有 step, 不 import 可疑模块)
3. 冒烟 (前 3 个种子跑通, 不抛异常)
"""
import ast
import hashlib
import importlib.util
import re
import sys

import numpy as np

import config
import common
import cap_policies

ALLOWED_IMPORTS = {"numpy", "math", "common", "cap_policies", "np"}


class CandidateError(Exception):
    """候选不可用. diff 不为 None 时, 说明候选本身是合法代码, 只是规模超限."""

    def __init__(self, msg, diff=None):
        super().__init__(msg)
        self.diff = diff


def extract_code(text):
    """从模型回复里取出 python 代码块; 优先含 'class Gen' 的块.

    容错: 模型偶尔不给围栏, 直接把类裸着写出来. 这时从第一个
    import/from/class Gen 行开始截取, 由 check_source 继续把关.
    """
    blocks = re.findall(r"```(?:python|py)?\s*\n(.*?)```", text, flags=re.S)
    if blocks:
        for blk in blocks:
            if "class Gen" in blk:
                return blk.strip() + "\n"
        return blocks[-1].strip() + "\n"
    if "class Gen" in text:
        lines = text.splitlines()
        for i, ln in enumerate(lines):
            s = ln.strip()
            if s.startswith(("import ", "from ", "class Gen")):
                return "\n".join(lines[i:]).strip() + "\n"
    raise CandidateError("回复里没有 ```python 代码块")


def check_source(src):
    try:
        tree = ast.parse(src)
    except SyntaxError as e:
        raise CandidateError(f"语法错误: {e.msg} (第 {e.lineno} 行)")
    classes = {n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)}
    if "Gen" not in classes:
        raise CandidateError(f"缺少 class Gen, 实际定义: {sorted(classes)}")
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            mod = getattr(node, "module", None) or (
                node.names[0].name if node.names else "")
            root = (mod or "").split(".")[0]
            if root not in ALLOWED_IMPORTS:
                raise CandidateError(f"不允许 import {root!r}")
    try:
        compile(src, "<cand>", "exec")
    except SyntaxError as e:
        raise CandidateError(f"编译失败: {e}")
    return src


def source_hash(src):
    norm = "\n".join(l.rstrip() for l in src.strip().splitlines())
    return hashlib.sha256(norm.encode()).hexdigest()[:12]


def load_source(src, name):
    """把源码写成文件并 import, 返回可调用的策略工厂."""
    path = f"{config.OUTBOX}/{name}.py"
    with open(path, "w") as f:
        f.write(src)
    spec = importlib.util.spec_from_file_location(f"cand_{name}", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[f"cand_{name}"] = mod
    try:
        spec.loader.exec_module(mod)
    except Exception as e:
        raise CandidateError(f"import 失败: {type(e).__name__}: {e}")
    if not hasattr(mod, "Gen"):
        raise CandidateError("模块里没有 Gen")

    def factory():
        return mod.Gen()

    return factory, path


def smoke(factory, seeds):
    """跑几个回合确认能跑; 返回 (ok, msg)."""
    policy = factory()
    for s in seeds:
        try:
            env = common.make_env(seed=s)
            obs, info = env.reset()
            policy = factory()
            done, step = False, 0
            while not done:
                a = np.asarray(policy.act(common.parse_obs(obs), info, step),
                               dtype=float).reshape(-1)
                if a.shape[0] != 4 or not np.all(np.isfinite(a)):
                    raise ValueError(f"动作非法: {a}")
                obs, r, term, trunc, info = env.step(a)
                step += 1
                done = bool(term or trunc)
            env.close()
        except Exception as e:
            return False, f"{type(e).__name__}: {e}"
    return True, "ok"


def diffstat(base_src, cand_src):
    """量一下这次改动到底动了多少行.

    我们要主张的是"一处定向改动". 如果模型整类重写并顺手改了 40 行,
    那"一处"就不成立 —— 所以必须逐轮记账, 而不是相信提示词.
    用归一化后的操作码序列做差 (忽略纯缩进/空行差异).
    """
    import difflib

    def norm(s):
        return [l.rstrip() for l in s.strip().splitlines() if l.strip()]

    a, b = norm(base_src or ""), norm(cand_src or "")
    added = removed = 0
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b).get_opcodes():
        if op in ("replace", "delete"):
            removed += i2 - i1
        if op in ("replace", "insert"):
            added += j2 - j1
    return dict(lines_base=len(a), lines_cand=len(b),
                added=added, removed=removed, changed=added + removed)


def build(text, name, smoke_seeds, base_src=None, max_diff=None):
    """三道闸 + 一道规模闸.

    规模闸 (max_diff): 改动行数超过上限直接判不合格, 不进评测.
    理由不是"省时间", 是"主张要成立" —— 我们要说"每次只改一处",
    那就得让这句话在代码层面为真, 而不是靠提示词自我约束.
    放在 smoke 之前: 规模是纯文本属性, 先判便宜的.
    """
    src = check_source(extract_code(text))
    diff = diffstat(base_src, src) if base_src is not None else None
    if diff and max_diff and diff["changed"] > max_diff:
        raise CandidateError(
            f"改动 {diff['changed']} 行 (+{diff['added']}/-{diff['removed']}), "
            f"超过上限 {max_diff} 行", diff)

    factory, path = load_source(src, name)
    ok, msg = smoke(factory, smoke_seeds)
    if not ok:
        raise CandidateError(f"冒烟失败: {msg}", diff)
    out = dict(src=src, hash=source_hash(src), path=path, factory=factory)
    if diff:
        diff["large"] = diff["changed"] > config.LARGE_DIFF_WARN
        out["diff"] = diff
    return out


def base_source(cls_name="CaPV0"):
    """取基线类的源码, 作为给模型的"当前实现"."""
    import inspect
    cls = getattr(cap_policies, cls_name)
    return inspect.getsource(cls)
