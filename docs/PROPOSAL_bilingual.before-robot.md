<!-- lang: English -->
# Gated Self-Improvement: does a statistical acceptance test stop an agent from talking itself into regressions?
**Track A · Brief A5 — *Improve a working method under a sealed evaluation* (RSI-Exam)**
Team: `<members>` · Contact: `<email>` · 13 November 2026
---
## 1. Question and motivation
A5 asks whether iterative revision that keeps "successful" changes transfers to hidden data. The weak point is the word *successful*: on ~100 evaluation episodes a ±5 pt swing is indistinguishable from a real improvement, so a loop that retains every version whose visible score did not fall is, in effect, retaining coin flips. We ask: **when the acceptance rule is a paired significance test rather than a point estimate, does the visible–hidden gap shrink — and what does it cost in throughput?**
Motivation comes from a pilot on this same task (3 trajectories × 20 rounds, now-discarded seed split): on the sealed split the permissive rule finished **28 pt below** its own starting point (dev −21), the tested rule **26 pt above** it (dev +20). The pilot also falsified our first guess — the two splits collapsed *together*, i.e. bad patches were destructive rather than overfitting — which is why the primary metric below compares *changes* against each split's own baseline rather than the raw dev−sealed difference.
## 2. Closest prior work
RSI-Exam (course brief) — sealed verifier, revision history, cost accounting; we adopt its protocol and define a small task outside text. Darwin Gödel Machine — self-modifying agent whose edits are validated on held-out data. STOP (Zelikman et al., 2023) — recursive self-improvement in which a sandboxed scorer accepts each rewrite, with no significance test. Voyager — self-verification of learned skills. Specification-gaming / reward-hacking literature describes the failure mode we quantify.
## 3. Task and environment
MuJoCo `FetchPickAndPlace`, 50 steps, isotropic observation noise σ = 10 mm — calibrated because the task saturates without it (0 mm → 99 %, 10 mm → 31 %). The artifact under improvement is a 56-line closed-loop grasp controller (code-as-policies); a **frozen** model (`deepseek-v4-pro`, T = 0.8, one call per round) rewrites it. 2 000 candidate episodes are pre-scored by three reference controllers and partitioned by their pass/fail signature into 8 strata, dealt proportionally into four equal 100-episode sets: dev A/B/C (visible) and **sealed**, frozen before round 1 (sha256 `30e484ce…`), unreadable from the loop, read **once** and batched after all runs. Composition is matched by construction; measured spread across the four sets is **0 pt** for all three references. A 20-line diff cap rejects wholesale rewrites before evaluation.
## 4. Baseline
Unmodified controller, no revision: **31 %** on dev A, **31 %** on sealed.
## 5. Proposed change (one)
Add an acceptance gate to the brief's `retain-if-pass` loop. Same candidate stream, three rules:
| Condition | Acceptance rule | Role |
|---|---|---|
| **C3** | accept every candidate | brief's original |
| **C4-crash** | reject only if dev drops > 10 pt | what a practitioner does by eye |
| **C4** | paired exact McNemar over the 100 same-episode outcomes, α = .05, accept only if improved > regressed | this project's claim |
Only the acceptance rule differs; 20 rounds per condition, identical prompt, budget and starting point. Each rejection is written back into the next prompt together with its reason (e.g. "this edit changed the outcome of 0 of 100 episodes"), so the model is told why an edit was not kept.
## 6. Primary metric
**Δsealed − Δdev**, each Δ taken against that split's own starting point. Secondary: share of accepted changes that lowered sealed by > 1 pt (our own measure of a harmful acceptance), peak-to-final sealed give-back, no-op rate (candidates with 0 discordant episodes), and cost per accepted improvement.
## 7. Budget
60 model calls (3 × 20), ≈ 0.7 M completion tokens, **< US$5**; 61 controller evaluations × 11 s ≈ **11 min CPU**; **0 GPU hours**; one sealed read. ≈ 3 h wall clock, 2 person-days including analysis.
## 8. Smaller fallback
If the controller saturates again or patches stop varying: 2 conditions × 10 rounds at σ = 20 mm. If the simulation stack breaks: move the artifact to a code-repair harness on HumanEval+ (82 visible / 82 sealed, EvalPlus augmented tests as the sealed verifier) — gate, protocol and metrics unchanged.
> *Disclosure.* The pilot's numbers come from a discarded seed split and are cited as motivation only; every number in the report will be a new run. *Generative-AI statement:* the model writes the patches; the authors wrote the prompt, the size cap, the gate and the analysis.

<!-- pagebreak -->

<!-- lang: 中文 -->
# 门控式自我改进：统计检验能阻止智能体把自己越改越差吗？
**Track A · Brief A5 —— *在密封评测下改进一个已经能用的方法*（RSI-Exam）**
团队：`<members>` · 联系：`<email>` · 2026 年 11 月 13 日
---
## 1. 问题与动机
A5 问的是：不断保留「成功」改动的迭代修改，能不能迁移到隐藏数据上。软肋就在「成功」这个词——在约 100 个评测回合上，±5 个百分点的波动和真实提升根本分不开，所以「可见分数没跌就保留」的循环，实际上保留的是抛硬币的结果。我们要回答：**当接受规则从「看分数涨没涨」换成「配对显著性检验」，可见与隐藏之间的缺口会不会收窄——代价又要付多少？**
动机来自同一任务上的预实验（3 条轨迹 × 20 轮，种子划分已废弃）：在密封集上，宽松规则最终比自己的起点低 **28 个百分点**（dev −21），带检验的规则则高 **26 个百分点**（dev +20）。预实验还推翻了我们最初的猜测——两套卷是一起塌的，也就是说坏补丁属于「破坏」，而不是「过拟合」。这也是主指标改为比较*变化量*（各自相对本卷起点）的原因，而不是直接看 dev−sealed 的差值。
## 2. 最接近的已有工作
RSI-Exam（课程 brief）——密封验证器、修订历史、成本核算；我们沿用它的协议，并在文本之外定义一个小任务。Darwin Gödel Machine——在留出数据上验证每一次自我修改。STOP（Zelikman 等，2023）——由沙箱评分器接受每次改写的递归自我改进，但没有显著性检验。Voyager——对习得技能做自我验证。规范博弈 / 奖励黑客文献描述的正是我们要量化的那种失效。
## 3. 任务与环境
MuJoCo `FetchPickAndPlace`，50 步，各向同性观测噪声 σ = 10 mm——这个值经过校准，因为不加噪声任务会饱和（0 mm → 99%，10 mm → 31%）。被改进的对象是一个 56 行的闭环抓取控制器（code-as-policies），由**冻结**的模型（`deepseek-v4-pro`，T = 0.8，每轮一次调用）负责改写。2000 个候选回合先由三个参考控制器打分，按「通过 / 失败」签名分成 8 层，再按比例分进四个各 100 回合的集合：dev A/B/C（可见）与 **sealed**（密封）。密封集在第 1 轮之前就冻结（sha256 `30e484ce…`），循环内读不到，全部跑完后一次性批量读取。构成上按构造匹配，三个参考在四套卷上的实测极差为 **0 个百分点**。所有候选还要过一道 20 行 diff 上限，整篇重写会在评测前就被拒掉。
## 4. 基线
未修改的控制器、不做任何修订：dev A **31%**，sealed **31%**。
## 5. 拟议改动（一项）
在 brief 的 `retain-if-pass` 循环上加一道「接受门」。候选流完全相同，只换三种规则：
| 条件 | 接受规则 | 角色 |
|---|---|---|
| **C3** | 全部接受 | brief 原版 |
| **C4-crash** | 只有 dev 跌幅 > 10 pt 才拒绝 | 人眼看图会采取的做法 |
| **C4** | 对同一 100 个回合做配对精确 McNemar（α=.05），仅当改善数多于退化数才接受 | 本项目的主张 |
只有接受规则不同。每条件 20 轮，提示词、预算、起点完全一致。每次拒绝都会连同理由写回下一次提示词（例如「这次修改改变了 100 个回合中的 0 个」），让模型知道自己为什么没被采纳。
## 6. 主指标
**Δsealed − Δdev**，两个 Δ 各自相对本卷自己的起点。次要指标：被接受却让 sealed 掉了 > 1 pt 的改动占比（我们自己定义的「有害接受」）、sealed 从峰值到终值的回吐、空转率（没有任何不一致回合的候选）、以及每个有效改进的花费。
## 7. 预算
60 次模型调用（3 × 20），约 0.7 M completion token，**< 5 美元**；61 次控制器评测 × 11 秒 ≈ **11 分钟 CPU**；**0 GPU 小时**；一次密封读取。约 3 小时挂钟时间，含分析共 2 人日。
## 8. 更小的退路
如果控制器再次饱和、或补丁不再有变化：改成 2 条件 × 10 轮，σ = 20 mm。如果仿真栈坏了：把对象换到 HumanEval+ 上的代码修复回路（82 可见 / 82 密封，EvalPlus 增强测试作密封验证器）——门、协议和指标都不变。
> *披露。* 预实验的数字来自已废弃的种子划分，仅作动机引用；报告里的每个数字都会来自新一轮运行。*生成式 AI 声明：* 补丁由模型写；提示词、规模上限、接受门和全部分析由作者完成。
