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
