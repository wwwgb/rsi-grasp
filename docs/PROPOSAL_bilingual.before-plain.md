<!-- lang: English -->
# Patching a robot's grasp policy: can a statistical acceptance test stop an embodied agent from talking itself into regressions?
**Track A · Brief A5 — *Improve a working method under a sealed evaluation* (RSI-Exam) · Domain: robot manipulation**
Team: `<members>` · Contact: `<email>` · 13 November 2026
---
## 1. Question and motivation
In a robotics lab this revision loop has a physical form: a grasp controller drops objects on the bench, someone edits a few lines, re-runs it on the cell, sees the success rate tick up by a few points, and commits. Because every real episode costs wall-clock robot time, that re-run is a few dozen trials at best — exactly the regime where noise passes for progress. A5 asks whether such iterative revision transfers to hidden data. The weak point is the word *successful*: on ~100 episodes a ±5 pt swing is indistinguishable from a real improvement, so a loop that keeps every version whose visible score did not fall is, in effect, keeping coin flips. We ask: **when the acceptance rule is a paired significance test rather than a point estimate, does the visible–hidden gap shrink — and what does it cost in throughput?**
Motivation comes from a pilot on this same cell (3 trajectories × 20 rounds, now-discarded seed split): on the sealed split the permissive rule finished **28 pt below** its own starting point (dev −21), the tested rule **26 pt above** it (dev +20). The pilot also falsified our first guess — the two splits collapsed *together*, i.e. bad patches broke the controller rather than overfitting the visible episodes — which is why the primary metric compares *changes* against each split's own baseline.
## 2. Closest prior work
RSI-Exam (course brief) — sealed verifier, revision history, cost accounting; we adopt its protocol on a robot task rather than on text. RoboCat (Bousmalis et al., 2023) — a self-improving robot agent that retrains on its own rollouts, with no acceptance test before adoption. Eureka / DrEureka (Ma et al., 2023, 2024) — LLM-authored robot reward and domain-randomisation code for sim-to-real. Code as Policies (Liang et al., 2023) — the controller form we improve; revertible code is what makes a 20-line patch a meaningful unit. Darwin Gödel Machine and STOP (Zelikman et al., 2023) validate each rewrite on held-out data or in a sandbox, but with no significance test. Henderson et al. (2018) and Agarwal et al. (2021) show how little a few seeds or episodes supports — we turn that into an acceptance rule.
## 3. Task and environment
MuJoCo `FetchPickAndPlace` — the digital twin of a tabletop pick-and-place cell: 7-DoF arm, two-finger gripper, 50 control steps, 4-D end-effector actions (Δx, Δy, Δz, gripper). Observation noise is isotropic σ = 10 mm on every parsed channel — gripper pose, object pose, relative offsets — standing in for wrist-camera pose error, calibration drift and object-pose estimation error on a real cell; calibrated because the task saturates without it (0 mm → 99 %, 10 mm → 31 %). The artifact under improvement is a 56-line closed-loop grasp controller (code-as-policies); a **frozen** model (`deepseek-v4-pro`, T = 0.8, one call per round) rewrites it. 2 000 candidate episodes are pre-scored by three reference controllers and partitioned by pass/fail signature into 8 strata, dealt proportionally into four equal 100-episode sets: dev A/B/C (visible) and **sealed**, frozen before round 1 (sha256 `30e484ce…`), unreadable from the loop, read **once** and batched after all runs. Composition is matched by construction; measured spread across the four sets is **0 pt** for all three references. A 20-line diff cap rejects wholesale rewrites before evaluation.
## 4. Baseline
Unmodified controller, no revision: **31 %** on dev A, **31 %** on sealed — the arm drops two attempts out of three.
## 5. Proposed change (one)
Add an acceptance gate to the brief's `retain-if-pass` loop. Same candidate stream, three rules:
| Condition | Acceptance rule | Role |
|---|---|---|
| **C3** | accept every candidate | brief's original |
| **C4-crash** | reject only if dev drops > 10 pt | what a practitioner does by eye |
| **C4** | paired exact McNemar over the 100 same-episode outcomes, α = .05, accept only if improved > regressed | this project's claim |
Only the acceptance rule differs; 20 rounds per condition, identical prompt, budget and starting point. Each rejection is written back into the next prompt with its reason (e.g. "this edit changed the outcome of 0 of 100 episodes") — the note a reviewer would put on the pull request before it ships to the cell.
## 6. Primary metric
**Δsealed − Δdev**, each Δ taken against that split's own starting point. A harmful acceptance is a patch that would have shipped to the cell and cost real grasps. Secondary: share of accepted changes that lowered sealed by > 1 pt, peak-to-final sealed give-back, no-op rate (candidates with 0 discordant episodes), and cost per accepted improvement.
## 7. Budget
60 model calls (3 × 20), ≈ 0.7 M completion tokens, **< US$5**; 61 controller evaluations × 11 s ≈ **11 min CPU**; **0 GPU hours**; one sealed read. ≈ 3 h wall clock, 2 person-days including analysis. On hardware the same 61 evaluations would be ≈ 11 h of robot time — which is why the gate also has to decide which patches deserve the cell.
## 8. Smaller fallback
If the controller saturates again or patches stop varying: 2 conditions × 10 rounds at σ = 20 mm (heavier sensor error, as on a poorly calibrated cell). If the simulation stack breaks: move the artifact to a code-repair harness on HumanEval+ (82 visible / 82 sealed, EvalPlus augmented tests as the sealed verifier) — gate, protocol and metrics unchanged.
> *Disclosure.* The pilot's numbers come from a discarded seed split and are cited as motivation only; every number in the report will be a new run. *Generative-AI statement:* the model writes the patches; the authors wrote the prompt, the size cap, the gate and the analysis.

<!-- pagebreak -->

<!-- lang: 中文 -->
# 给机械臂的抓取策略打补丁：统计检验能拦住具身智能体把自己越改越差吗？
**Track A · Brief A5 —— *在密封评测下改进一个已经能用的方法*（RSI-Exam）· 领域：机器人操作**
团队：`<members>` · 联系：`<email>` · 2026 年 11 月 13 日
---
## 1. 问题与动机
在机器人实验室里，这个迭代回路是有物理形态的：抓取控制器在台面上把物体掉了，有人改几行代码，在机器上重跑一遍，看到成功率涨了几个点，就提交了。因为每个真实回合都占用机械臂的实际时间，这一轮重跑最多也就几十次——而这正好是噪声冒充进步的区间。A5 问的正是：这种迭代修改能不能迁移到隐藏数据上。软肋在「成功」这个词——在约 100 个回合上，±5 个百分点的波动和真实提升分不开，所以「可见分数没跌就保留」的循环，实际上保留的是抛硬币的结果。我们要回答：**当接受规则从「看分数涨没涨」换成「配对显著性检验」，可见与隐藏之间的缺口会不会收窄——代价又要付多少？**
动机来自同一工位上的预实验（3 条轨迹 × 20 轮，种子划分已废弃）：在密封集上，宽松规则最终比自己的起点低 **28 个百分点**（dev −21），带检验的规则则高 **26 个百分点**（dev +20）。预实验还推翻了我们最初的猜测——两套卷是一起塌的，坏补丁是把控制器改坏了，而不是过拟合可见回合。这也是主指标改为比较*变化量*（各自相对本卷起点）的原因。
## 2. 最接近的已有工作
RSI-Exam（课程 brief）——密封验证器、修订历史、成本核算；我们把它搬到机器人任务上，而不是文本上。RoboCat（Bousmalis 等，2023）——靠自己的 rollout 迭代训练的自我改进机器人智能体，采纳新数据前没有接受检验。Eureka / DrEureka（Ma 等，2023、2024）——用 LLM 写机器人奖励与域随机化代码，面向 sim-to-real。Code as Policies（Liang 等，2023）——我们改进的控制器形态；可回滚的代码才让「20 行补丁」成为一个有意义的单位。Darwin Gödel Machine 与 STOP（Zelikman 等，2023）在留出集或沙箱里验证每次改写，但没有显著性检验。Henderson 等（2018）与 Agarwal 等（2021）说明几个种子、几个回合的评测撑不起结论——我们把它变成一条接受规则。
## 3. 任务与环境
MuJoCo `FetchPickAndPlace`——一张桌面抓取工位的数字孪生：7 自由度机械臂、两指夹爪、50 个控制步，动作是 4 维末端增量（Δx, Δy, Δz, 夹爪）。观测噪声为各向同性 σ = 10 mm，加在每个解析通道上（夹爪位姿、物体位姿、相对偏移），对应真机上的腕部相机位姿误差、标定漂移和物体位姿估计误差；这个值经过校准，因为不加噪声任务会饱和（0 mm → 99%，10 mm → 31%）。被改进的对象是一个 56 行的闭环抓取控制器（code-as-policies），由**冻结**的模型（`deepseek-v4-pro`，T = 0.8，每轮一次调用）改写。2000 个候选回合先由三个参考控制器打分，按「通过 / 失败」签名分成 8 层，按比例分进四个各 100 回合的集合：dev A/B/C（可见）与 **sealed**（密封）。密封集在第 1 轮前冻结（sha256 `30e484ce…`），循环内读不到，全部跑完后一次性批量读取。构成按构造匹配，三个参考在四套卷上的实测极差为 **0 个百分点**。所有候选还要过一道 20 行 diff 上限，整篇重写在评测前就被拒掉。
## 4. 基线
未修改的控制器、不做任何修订：dev A **31%**，sealed **31%**——三次尝试掉两次。
## 5. 拟议改动（一项）
在 brief 的 `retain-if-pass` 循环上加一道「接受门」。候选流完全相同，只换三种规则：
| 条件 | 接受规则 | 角色 |
|---|---|---|
| **C3** | 全部接受 | brief 原版 |
| **C4-crash** | 只有 dev 跌幅 > 10 pt 才拒绝 | 人眼看图会采取的做法 |
| **C4** | 对同一 100 个回合做配对精确 McNemar（α=.05），仅当改善数多于退化数才接受 | 本项目的主张 |
只有接受规则不同。每条件 20 轮，提示词、预算、起点完全一致。每次拒绝都会连同理由写回下一次提示词（例如「这次修改改变了 100 个回合中的 0 个」）——相当于评审在补丁上机前留下的批注。
## 6. 主指标
**Δsealed − Δdev**，两个 Δ 各自相对本卷自己的起点。所谓有害接受，就是那种会装上机器、白白丢掉真实抓取的补丁。次要指标：被接受却让 sealed 掉了 > 1 pt 的改动占比、sealed 从峰值到终值的回吐、空转率（没有任何不一致回合的候选）、以及每个有效改进的花费。
## 7. 预算
60 次模型调用（3 × 20），约 0.7 M completion token，**< 5 美元**；61 次控制器评测 × 11 秒 ≈ **11 分钟 CPU**；**0 GPU 小时**；一次密封读取。约 3 小时挂钟时间，含分析共 2 人日。真机上同样 61 次评测约需 11 小时机器人时间——所以门控还得决定哪些补丁值得占用机器。
## 8. 更小的退路
如果控制器再次饱和、或补丁不再有变化：改成 2 条件 × 10 轮，σ = 20 mm（传感器误差更大，相当于标定不好的工位）。如果仿真栈坏了：把对象换到 HumanEval+ 上的代码修复回路（82 可见 / 82 密封，EvalPlus 增强测试作密封验证器）——门、协议和指标都不变。
> *披露。* 预实验的数字来自已废弃的种子划分，仅作动机引用；报告里的每个数字都会来自新一轮运行。*生成式 AI 声明：* 补丁由模型写；提示词、规模上限、接受门和全部分析由作者完成。
