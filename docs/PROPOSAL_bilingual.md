<!-- lang: English -->
# Patching a robot's grasp policy: can a simple statistical check stop an embodied agent from talking itself into regressions?
**Track A · Brief A5 — *Improve a working method under a sealed evaluation* (RSI-Exam) · Domain: robot manipulation**
Team: `<members>` · Contact: `<email>` · 13 November 2026
---
## 1. Question and motivation
A grasp controller drops objects. Someone edits a few lines, runs it again on the cell, sees the success rate move up a few points, and commits. That is how robot code usually improves — and where it usually goes wrong: after a few dozen trials, a three-point gain cannot be told apart from noise.
We ask one question: **if a patch is kept only when its gain is larger than the noise, does the improvement still hold on episodes the loop never sees — and how many rounds does that caution cost?**
A pilot on this cell (3 runs × 20 rounds, seed split since discarded) points the same way: the permissive rule ended **28 pt below** its own start, the cautious rule **26 pt above** it. The pilot also showed what actually breaks. Bad patches do not quietly overfit the visible episodes; they break the controller, and both sheets fall together. That is why we measure *change* against each sheet's own start.
## 2. Closest prior work
Text-side self-improvement (RSI-Exam, Darwin Gödel Machine, STOP) keeps a rewrite once a scorer approves it; none asks whether the gain could be noise. Robot-side, RoboCat retrains on its own rollouts without checking the new data first, and LLM-written robot code (Eureka, DrEureka) targets sim-to-real transfer rather than the decision to stop editing. Two evaluation studies (Henderson et al. 2018; Agarwal et al. 2021) show how little a few seeds or episodes support; we turn that into a rule the loop must obey. The artifact is a Code-as-Policies controller — plain code, so a 20-line edit is a meaningful unit.
## 3. Task and environment
MuJoCo `FetchPickAndPlace`: a tabletop cell in simulation — 7-DoF arm, two-finger gripper, 50 steps, four numbers per action (three directions plus gripper). Every observation carries σ = 10 mm of noise, the slack a real cell has from wrist-camera pose error, calibration drift and object-pose estimation. Without it the task saturates (0 mm → 99 %, 10 mm → 31 %); 10 mm is where there is still room to improve.
The artifact is a 56-line grasp controller. A frozen model (`deepseek-v4-pro`, T = 0.8, one call per round) rewrites it.
Data: 2 000 episodes, pre-scored by three reference controllers and grouped by which of them pass, then dealt in proportion into four equal sets of 100. Three are visible (dev A/B/C); the fourth is the exam sheet — frozen before round 1 (sha256 `30e484ce…`), unreadable from the loop, opened once after all runs. The sets are matched by construction: all three references agree within 0 pt. Edits longer than 20 lines are rejected before evaluation.
## 4. Baseline
Unmodified controller, no revision: **31 %** visible, **31 %** on the exam sheet — two failures in three.
## 5. Proposed change (one)
Keep the loop; change only the rule for keeping a patch:
| Condition | Rule for keeping a patch | Role |
|---|---|---|
| **C3** | keep every patch | the brief's original |
| **C4-crash** | drop it only if the visible score falls more than 10 pt | what people do by eye |
| **C4** | compare the same 100 episodes before and after; keep only if clearly more flipped from fail to pass than the other way | this project's claim |
“Clearly” has a fixed bar: the gap must be larger than chance produces 19 times out of 20. Everything else is held fixed — same prompt, same budget, same start, 20 rounds per condition. A rejected patch returns with its reason (“this edit changed 0 of 100 episodes”) — the note a reviewer would leave before the patch reaches the cell.
## 6. Primary metric
**Δexam − Δvisible**, each measured from its own sheet's start: the number that says whether visible progress was real. Also reported: how often a kept patch made the exam sheet worse, how far the exam score fell back from its peak, how often a patch changed nothing, and cost per real gain.
## 7. Budget
60 model calls (3 × 20), ≈ 0.7 M output tokens, **< US$5**; 61 evaluations × 11 s ≈ **11 min CPU**; **0 GPU hours**; one opening of the exam sheet. ≈ 3 h wall clock, 2 person-days with analysis. On a real cell those 61 evaluations would cost ≈ 11 h of robot time — which is why the rule must also decide which patches deserve the cell.
## 8. Smaller fallback
If the controller saturates or patches stop changing: 2 conditions × 10 rounds at σ = 20 mm (a worse-calibrated cell). If the simulator stack breaks: run the same loop on HumanEval+ code repair (82 visible / 82 sealed, EvalPlus tests as the exam sheet) — rule, protocol and metrics unchanged.
! *References (short form).* RoboCat (Bousmalis et al., 2023); Eureka (Ma et al., 2023); DrEureka (Ma et al., 2024); Code as Policies (Liang et al., ICRA 2023); Darwin Gödel Machine (Zhang et al., 2025); STOP (Zelikman et al., 2023); Deep RL That Matters (Henderson et al., AAAI 2018); Statistical Precipice (Agarwal et al., NeurIPS 2021). Full entries in the submission.
> *Disclosure.* Pilot numbers come from a discarded seed split and serve only as motivation; every number in the report will be new. *Generative-AI statement:* the model writes the patches; the authors wrote the prompt, the 20-line cap, the rule and the analysis.

<!-- pagebreak -->

<!-- lang: 中文 -->
# 给机械臂的抓取策略打补丁：加一道简单的统计检查，能拦住「越改越差」吗？
**Track A · Brief A5 —— *在密封评测下改进一个已经能用的方法*（RSI-Exam）· 领域：机器人操作**
团队：`<members>` · 联系：`<email>` · 2026 年 11 月 13 日
---
## 1. 问题与动机
抓取控制器把物体掉了。有人改几行代码，在机器上再跑一遍，看到成功率涨了几个点，就提交了。机器人代码大多是这样改进的，问题也出在这里：只跑几十次时，三个点的涨幅落在噪声范围之内，分不出真假。
我们只问一件事：**如果只在「涨幅大过噪声」时才保留改动，这些改进在循环没见过的回合上还算数吗？这份谨慎又要多花多少轮？**
同一工位上的试点（3 条轨迹 × 20 轮，题目划分已作废）指向同一结论：宽松规则最后比自己的起点低 **28 个百分点**，加了检查的规则高 **26 个百分点**。试点还说明真正坏在哪里——坏补丁不是悄悄过拟合可见回合，而是直接把控制器改坏，两套卷一起塌。所以主指标比较的是变化量，各自相对本卷的起点计算。
## 2. 最接近的工作
文本上的自我改进（RSI-Exam、Darwin Gödel Machine、STOP）：评分器认可就保留改写，没有人问过「这点涨幅会不会只是噪声」。机器人这边，RoboCat 用自己产生的数据继续训练，但不先检验新数据；Eureka / DrEureka 让模型写机器人代码与随机化设置，关注的是搬到真机，而不是「何时停止修改」这个决定。两篇评测研究（Henderson 等 2018；Agarwal 等 2021）说明几个种子、几个回合撑不起结论；我们把它变成循环必须遵守的一条规则。被改的对象是 Code as Policies 式控制器——就是可读的代码，所以 20 行的改动是一个有意义的单位。
## 3. 任务与环境
MuJoCo `FetchPickAndPlace`，一个仿真的桌面工位：7 自由度机械臂、两指夹爪、50 步，每步 4 个数（三个方向加夹爪）。每个观测都带 σ = 10 mm 的噪声，相当于真机上腕部相机位姿误差、标定漂移和物体位姿估计误差的量级。不加噪声任务会饱和（0 mm → 99%，10 mm → 31%）；10 mm 是「还有提升空间」的位置。
被改的是一个 56 行的抓取控制器，由冻结的模型（`deepseek-v4-pro`，T = 0.8，每轮一次调用）改写。
题目：2000 个回合，先由三个参考控制器各跑一遍，按「谁能过」分组，再按比例分进四个各 100 回合的集合。三套可见（dev A/B/C），第四套封存——第 1 轮之前冻结（sha256 `30e484ce…`），循环里读不到，全部跑完后打开一次。四套的构成按构造对齐，三个参考的实测差距都在 0。超过 20 行的改动，评测前退回。
## 4. 基线
原样不动、不做修改：可见卷 **31%**，考卷 **31%**，三次里失败两次。
## 5. 拟议改动（一项）
循环不动，只改「什么样的改动可以留下」这一条：
| 条件 | 留下的规则 | 角色 |
|---|---|---|
| **C3** | 全部留下 | 课程原版 |
| **C4-crash** | 只有可见分数跌超过 10 pt 才退回 | 人眼看图的做法 |
| **C4** | 把同样 100 个回合改前改后对比；明显变好的回合多于变坏的，才留下 | 本项目的主张 |
「明显」有固定门槛：差距要大到「偶然出现的机会不到 1/20」。其余全部固定——同一份提示词、同样的预算、同一个起点，每条件 20 轮。被退回的改动带着理由回到下一次提示词（「这次改了 100 个回合里的 0 个」），相当于评审在补丁上机前写的批注。
## 6. 主指标
**Δ考卷 − Δ可见**，两个变化量各自从本卷起点算，这个数回答「可见的进步是不是真的」。另外报告：留下的改动里有多少反而弄坏了考卷、考卷从最高点退回来多少、有多少改动没改变任何一个回合、以及每一次真实改进的成本。
## 7. 预算
60 次模型调用（3 × 20），约 0.7 M 输出 token，**不到 5 美元**；61 次评测 × 11 秒 ≈ **11 分钟 CPU**；**0 GPU 小时**；考卷只打开一次。约 3 小时挂钟时间，加分析 2 人日。真机上这 61 次评测约要 **11 小时**机器时间——所以这条规则还得决定：哪些补丁值得占用机器。
## 8. 更小的退路
如果控制器又饱和了、或补丁不再变化：改 2 条件 × 10 轮，σ = 20 mm（相当于标定更差的工位）。如果仿真环境坏了：把这套循环接到 HumanEval+ 的代码修复上（82 可见 / 82 密封，EvalPlus 测试当考卷），规则、流程和指标都不变。
! *参考文献（简写）。* RoboCat（Bousmalis 等，2023）；Eureka（Ma 等，2023）；DrEureka（Ma 等，2024）；Code as Policies（Liang 等，ICRA 2023）；Darwin Gödel Machine（Zhang 等，2025）；STOP（Zelikman 等，2023）；Deep RL That Matters（Henderson 等，AAAI 2018）；Statistical Precipice（Agarwal 等，NeurIPS 2021）。完整条目见提交附录。
> *披露。* 试点数字来自已作废的题目划分，仅作动机引用；报告中每个数字都将来自新一轮运行。*生成式 AI 声明：* 补丁由模型写；提示词、20 行上限、这条规则与全部分析由作者完成。
