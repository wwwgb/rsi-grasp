"""全局配置: 路径 / 任务常量 / 种子切分 / 预算.

设计要点
--------
1. 复用旧 rsi_lab 的仿真原语 (make_env / parse_obs / holding / classify_failure),
   避免协议漂移; 旧的公开数字必须能被本套 harness 逐位复现 (见 tests/test_protocol.py).
2. 任务 = FetchPickAndPlace + 观测噪声 σ=0.01.
   无噪声时 v2b=99%/v1=98%, 已饱和, 无法承载"迭代改进"; σ=0.01 下 v2b 掉到 77%,
   既打开改进空间, 也引入了"针对特定噪声实现调参"的真实过拟合通道.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RSI_LAB = os.environ.get(
    "RSI_LAB",
    os.path.join(HERE, "rsi_lab"),
)
if RSI_LAB not in sys.path:
    sys.path.insert(0, RSI_LAB)

# ---- 任务 ----
ENV_NAME = "FetchPickAndPlace"
MAX_STEPS = 50
OBS_NOISE = 0.01          # 10mm. 无噪声 = 饱和; 见 docstring
N_EVAL = 100

# ---- 种子 ----
# v1 切分 (2026-11-12 那一轮用过, 已作废, 仅供 tests/test_protocol.py 复现旧数字).
# 作废原因: dev 24% vs sealed 31%, 两套题难度差 7pt, 使 "dev - sealed" 不可解释.
LEGACY_DEV = {"A": list(range(1234, 1334))}
LEGACY_SEALED = list(range(5000, 5100))

# v2 切分: resplit.py 用"配对分层"生成, 四个集合的基线难度按构造相同.
# 由 split.json 提供, 不要手改 —— 里面的哈希是全套流程的冻结凭证.
# 文件不存在时退回 v1 (只用于跑 resplit.py 之前的自举, 会打印警告).
SPLIT_FILE = os.environ.get("RSI_SPLIT", os.path.join(HERE, "split.json"))
if os.path.exists(SPLIT_FILE):
    with open(SPLIT_FILE) as _f:
        _SPLIT = json.load(_f)
    SPLIT_VERSION = _SPLIT["version"]
    SPLIT_CREATED = _SPLIT["created"]
    DEV_SPLITS = {k: list(_SPLIT["sets"][k]) for k in ("A", "B", "C")}
    SEALED_SEEDS = list(_SPLIT["sets"]["sealed"])
else:
    SPLIT_VERSION = 1
    SPLIT_CREATED = "2026-11-12"
    DEV_SPLITS = {k: list(v) for k, v in LEGACY_DEV.items()}
    SEALED_SEEDS = list(LEGACY_SEALED)
    print(f"[config] 警告: 缺少 {SPLIT_FILE}, 退回 v1 切分 (dev 与 sealed 难度不等)")
# 已烧毁、永不使用: 6000-6099 用于 11/12 的可行性核验
BURNED_SEEDS = list(range(6000, 6100))

# ---- 补丁规模上限 ----
# 提示词里写"只改一处", 模型给的是"整类重写 + 一处改动" (实测 4-19 行 / 基线 56 行).
# 这里加一道硬闸: 相对当前保留策略的改动行数超过上限, 直接判不合格, 不进评测.
# 默认 20 = 类体量的三分之一左右, 意图是拦住"整类重写", 而不是拦"改得多一点".
# 用 --max-diff 覆盖; 设 0 表示不设限.
MAX_DIFF_LINES = int(os.environ.get("RSI_MAX_DIFF", "20"))
# 超过这个行数只记账 (soft flag), 用于事后分析"改动规模 vs 是否白改"
LARGE_DIFF_WARN = int(os.environ.get("RSI_LARGE_DIFF", "12"))

# ---- 预算 ----
MAX_CALLS_PER_PROBLEM = 4     # matched budget 上限 (本任务=每轮 1 次生成)
DEFAULT_ROUNDS = 30

# ---- 模型 ----
# 凭据优先取环境变量; 否则读 ~/.config/rsi/env.sh (600, 不进仓库).
_CRED = os.path.expanduser("~/.config/rsi/env.sh")
if not os.environ.get("RSI_API_KEY") and os.path.exists(_CRED):
    with open(_CRED) as _f:
        for _line in _f:
            _line = _line.strip()
            if _line.startswith("export ") and "=" in _line:
                _k, _v = _line[7:].split("=", 1)
                os.environ.setdefault(_k.strip(), _v.strip().strip('"').strip("'"))

API_BASE = os.environ.get("RSI_API_BASE", "https://api.deepseek.com")
API_KEY = os.environ.get("RSI_API_KEY", "")
MODEL = os.environ.get("RSI_MODEL", "deepseek-v4-pro")
TEMPERATURE = float(os.environ.get("RSI_TEMPERATURE", "0.8"))
MAX_TOKENS = int(os.environ.get("RSI_MAX_TOKENS", "32768"))

# ---- 产出 ----
ARTIFACTS = os.environ.get("RSI_ARTIFACTS", HERE)
RUNS = os.path.join(ARTIFACTS, "runs")
BENCH = os.path.join(HERE, "bench")
OUTBOX = os.path.join(ARTIFACTS, "outbox")
