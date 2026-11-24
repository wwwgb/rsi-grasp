"""补丁提议器: 把"当前实现 + 归因报告 + 被拒历史"变成一个新版本的策略类.

两种 provider:
  stub  从 bench/ 顺序取预写好的候选 —— 不花 API, 用来验证管道与门控本身
  http  调 OpenAI 兼容端点 (RSI_API_BASE / RSI_API_KEY / RSI_MODEL)

为什么要求"输出整个类"而不是 diff: 见 make_policy.py 顶部说明.
"""
import json
import os
import textwrap

import config

SYSTEM = """你在改进一个机器人抓取控制器（FetchPickAndPlace）。
你的唯一任务是针对给定的失败归因，做**一处**最小改动，输出完整的新类。
不要重写整个控制流程，不要同时修多个问题，不要引入随机性。"""

TEMPLATE = """# 任务
FetchPickAndPlace，7-DoF 机械臂，每回合最多 {steps} 步。
观测含高斯噪声 σ={noise}（10mm 量级），所以**对单次读数的信任要降低**：
需要过滤、平均、或加迟滞的地方优先考虑。

动作 4 维: [dx, dy, dz, 夹爪], 前三维是末端增量（约 1.0 = 5cm），
夹爪 +1=张开, -1=闭合。成功判据: 回合结束时物体距目标 < 5cm。

# 观测字段 p
p["grip"]    末端位置 (3,)
p["obj"]     物体位置 (3,)
p["gstate"]  两指关节开度 (2,)  求和 < {closed} 视为闭合
p["goal"]    目标位置 (3,)

# 可用接口（基类 BaseCaP 已提供，不要重写）
self.K                   # P 增益, move_to 用它
self.move_to(p, target, slow=1.0)   -> 动作(4,)
self.at(p, target, tol=0.012)       -> bool
self.gripper_cmd         # 先赋值, move_to 会把它塞进第 4 维
self.phase, self.t, self.stash      # 状态机与临时存储
held(p)                  # 模块级函数: 闭合且物体在指间

# 当前实现
```python
{base_src}
```

# 本轮失败归因（dev 集，同一批种子）
{attribution}

# 已经试过、被判定为无效或有害的改动（不要重复）
{rejected}

# 输出要求
只输出一个 ```python 代码块，内容是一个完整类：

```python
import numpy as np
from cap_policies import BaseCaP, held, OPEN, CLOSE

class Gen(BaseCaP):
    \"\"\"一句话说明这次改了什么、针对哪个失败簇。\"\"\"
    def step(self, p, info, step):
        ...
```

硬性约束:
- 必须叫 Gen 且继承 BaseCaP
- 必须实现 step(self, p, info, step) 返回长度 4 的 np.ndarray，全部是有限值
- 只能 import numpy / math / cap_policies / common
- 不许读写文件、不许联网、不许 sleep、不许用随机数
- 不要用 self.t 之外的时间信息；step 从 0 开始，上限 {steps}
- **相对下面这份"当前实现"，允许的改动量不超过 {max_diff} 行**（增行+删行合计）。
  超了会被直接判不合格、连评测都不做。所以别整类重写：保留原有结构，
  只在必要的那一处动刀。其他看着不顺眼的地方，这轮**不许碰**。
"""


class InsufficientBalance(RuntimeError):
    """The provider rejected the request before generation."""


def billing_rejection(row):
    return row.get("status") == "proposal_failed" and (
        row.get("error_code") == 402 or "402 Client Error" in row.get("error", ""))


def build_prompt(base_src, attribution, rejected, round_idx, steps=50, noise=0.01,
                 closed=0.075, max_diff=None):
    rejected_txt = "（无）" if not rejected else "\n".join(
        f"{i + 1}. [第 {r['round']} 轮被拒] {r['reason']}"
        for i, r in enumerate(rejected[-8:]))
    return TEMPLATE.format(steps=steps, noise=noise, closed=closed,
                           max_diff=max_diff if max_diff else "不限",
                           base_src=base_src.strip(),
                           attribution=attribution.strip(),
                           rejected=rejected_txt)


def _wrap(src):
    return "```python\n" + src.strip() + "\n```"


# ---------------- provider: stub ----------------

def stub(round_idx, order_path=None):
    """按 bench/order.json 的顺序返回预写候选."""
    order_path = order_path or os.path.join(config.BENCH, "order.json")
    with open(order_path) as f:
        order = json.load(f)
    if round_idx >= len(order):
        return None
    path = os.path.join(config.BENCH, order[round_idx])
    with open(path) as f:
        return _wrap(f.read())


# ---------------- provider: http ----------------

def http(prompt, retries=3, raw_path=None, usage=None, single_call=False):
    """调模型. 原始回复一律落盘 (审计 + 事后看它到底写了什么)."""
    import requests
    if not config.API_KEY:
        raise RuntimeError("未设置 RSI_API_KEY；先用 --proposer stub 跑通管道")
    base = config.API_BASE.rstrip("/")
    url = base + "/chat/completions" if base.endswith("/v1") else base + "/v1/chat/completions"
    payload = dict(
        model=config.MODEL,
        messages=[dict(role="system", content=SYSTEM),
                  dict(role="user", content=prompt)],
        temperature=config.TEMPERATURE,
        max_tokens=config.MAX_TOKENS,
    )
    if single_call:
        payload.update(thinking={"type": "enabled"}, reasoning_effort="high")
    last = None
    for attempt in range(1 if single_call else retries):
        try:
            r = requests.post(url, json=payload, timeout=900,
                              headers={"Authorization": f"Bearer {config.API_KEY}"})
            if r.status_code == 402:
                raise InsufficientBalance("DeepSeek returned HTTP 402 (insufficient balance)")
            r.raise_for_status()
            response = r.json()
            if usage is not None:
                usage.update(response.get("usage") or {})
            msg = response["choices"][0]["message"]
            content = msg.get("content") or ""
            if raw_path:
                with open(raw_path + f".try{attempt}.txt", "w") as f:
                    f.write(f"# model={payload['model']} max_tokens={payload['max_tokens']}\n")
                    if msg.get("reasoning_content"):
                        f.write("## reasoning\n" + msg["reasoning_content"] + "\n")
                    f.write("## content (len=%d)\n" % len(content))
                    f.write(content)
            if single_call or "class Gen" in content:
                return content
            last = ValueError(f"回复里没有 class Gen (len={len(content)})")
        except InsufficientBalance:
            raise
        except Exception as e:
            last = e
    raise RuntimeError(f"模型调用失败: {last}")


def propose(provider, prompt, round_idx, raw_path=None, single_call=False, usage=None):
    if provider == "stub":
        return stub(round_idx)
    if provider == "http":
        return http(prompt, raw_path=raw_path, usage=usage, single_call=single_call)
    raise KeyError(f"未知 provider {provider}")
