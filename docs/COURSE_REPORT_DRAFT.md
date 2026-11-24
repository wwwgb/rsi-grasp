# Do LLM-Generated Robot Policy Patches Transfer?

CUHK-Shenzhen NLP Final Project, Fall 2026

Track A5, custom task

龚博文 · 吕韶桐 · 侯静怡

[Typeset report PDF](../output/pdf/rsi-final-report.pdf) · [A2 poster PDF](../output/pdf/rsi-poster.pdf)

## Abstract

We study whether carrying accepted patches forward improves held-out performance under a fixed budget. On FetchPickAndPlace, independent sampling reached 56% in both runs, while iterative repair reached 92% and 98%. In the LIBERO-Plus replication, iterative repair averaged 36 percentage points above independent sampling for drawer opening and 4 points below it for bowl placement. Each task used two runs per procedure.

## Introduction

An agent can generate a plausible code change, run it on a simulator, and revise it after inspecting failures. The difficult decision is which changes should become the starting point for the next iteration. A strong first patch also raises a second question. Can the agent build on it, or would repeated independent attempts find a better patch for the same number of model calls?

In a preliminary experiment, a strict acceptance gate retained just one patch in 20 attempts. That patch increased development success from 31% to 53% and held-out success from 31% to 54%. Eighteen later proposals changed no development outcome. This motivates a matched comparison of independent search and iterative repair.

## Related work

Code as Policies demonstrates generation of executable robot controllers from language. Here the model receives existing controller source and descriptions of simulated failures as inputs and revises the source. RSI-Exam defines a resource-capped, versioned improvement protocol evaluated on hidden inputs. Our experiment applies that protocol to a single simulated manipulation task and tests the value of carrying forward both policy state and past feedback. [Code as Policies](https://arxiv.org/abs/2209.07753) · [RSI-Exam](https://rsi-exam.ai/)

## Method

The task is MuJoCo FetchPickAndPlace with 10 mm Gaussian observation noise and a 50-step episode. A rollout succeeds when the object is within 5 cm of the target at episode end. All runs begin from the same CaPV0 program and use the same 100 development scenarios. The model sees textual summaries of failure clusters and their associated motion statistics. Each candidate is limited to 20 added and deleted lines combined, checked for syntax and interface compliance, and smoke-tested before full evaluation.

For an eligible proposal, let *b* be the number of development scenarios that fail under the reference but pass under the candidate, and let *c* be the reverse count. We keep a candidate in consideration only if *b > c* and the two-sided exact McNemar test gives *p < .05*. Both procedures use this gate. Independent sampling compares every proposal with CaPV0 and selects the eligible proposal with the highest development score, preferring the earliest proposal for ties. Iterative repair compares each proposal with its running incumbent, uses the reject history in subsequent prompts, and returns the last accepted version. If there are no accepted or eligible candidates, the submitted policy is CaPV0.

## Evaluation

Each procedure has two independent runs of 20 DeepSeek Flash requests. Every run shares the output cap, scenario set, simulator settings, and edit limit. Malformed and duplicate proposals consume request budget. Each generated controller is evaluated in a separate network-disabled simulator process. Model requests, candidate sources, outcomes, and gate decisions are logged.

The primary metric is held-out success-rate gain over CaPV0. All final candidates are locked before the scorer evaluates them on the 100 new scenarios committed before generation. Secondary measures include development gain, the difference between held-out and development gains, rounds with zero success flips, API failures, token counts, and runtime. The independent and iterative procedures differ in both the choice of reference program and the reuse of prior feedback, so their comparison estimates the effect of the complete procedures.

## Results and failure analysis

### Historical gate comparison (v2)

| Acceptance rule | Accepted | Final dev | Final holdout | Harmful accepted |
| --- | ---: | ---: | ---: | ---: |
| Accept all | 20/20 | 26% | 16% | 7 |
| Reject dev drops greater than 10 pp | 14/20 | 54% | 43% | 3 |
| Exact paired gate | 1/20 | 53% | 54% | 0 |

The baseline was 31% on both splits. Harmful counts apply the pre-registered threshold of a decline greater than one percentage point, using integer success counts. The published artifact documents the correction to the historical floating-point labels. [Counting erratum](RESULTS_ERRATUM.md)

### Matched-budget search comparison (v3)

The exploratory DeepSeek V4 Pro attempt received 34 model responses before balance was exhausted. The formal comparison restarted both procedures with DeepSeek Flash and used the untouched holdout. Every formal run completed 20 API calls. [Billing interruption](V3_BILLING_INTERRUPTION.md)

| Procedure | Run | Dev success | Final holdout | Holdout gain |
| --- | ---: | ---: | ---: | ---: |
| Independent sampling | 1 | 53% | 56% | +22 pp |
| Independent sampling | 2 | 53% | 56% | +22 pp |
| Iterative C4 | 1 | 91% | 92% | +58 pp |
| Iterative C4 | 2 | 92% | 98% | +64 pp |

CaPV0 scored 31% on development and 34% on the holdout. Iteration averaged 95% held-out success versus 56% for independent sampling, a 39 percentage-point difference. Both iterative runs accepted two patches. In independent sampling, seven responses per run exceeded the edit limit, leaving 13 of 20 candidates per run for full evaluation. All 20 iterative candidates per run reached full evaluation. The budget matches model calls and output caps. It permits differences in how often each procedure produces an evaluable patch. These four runs support comparing the complete procedures. They do not isolate the value of state reuse, feedback, or automated filtering individually. [Verified results and resource use](RESULTS_v3.md)

### Paired simulation replays and release diagnostic

![Four paired simulator scenes showing accepted tabletop and elevated improvements, a rejected regression, and two successful finalists with different release behavior](../figures/fig_v3_flash_replays.png)

**Simulation replay figure (Figure 2 in the PDF).** Each pair uses the same development scenario and observation-noise sequence. The views show the final step, with object-to-goal distance and the binary outcome below each image. Panels (a)–(c) compare the incumbent with a proposed patch. Panel (d) compares the two locked iterative finalists. The held-out success rates in the table above come from the separate batch evaluation.

The first two panels show proposals that improved grasping. In (a), moving toward the object during gripper closure helped the accepted candidate reach the tabletop goal. Over 100 development episodes, this patch turned **43 failures into successes** with **zero** reversals. In (b), a deeper approach and slower lift recovered an elevated goal. The full round had **39 improvements and 1 regression**, and the gate accepted the patch. In (c), a rejected candidate left the block on the table, increasing the final distance from **3.2 cm to 25.7 cm**. That proposal improved **6** development episodes and regressed **12**, so the incumbent stayed in place.

Panel (d) shows two successes under the position criterion with different gripper behavior. The second iterative finalist finished **53 of 54** tabletop development episodes both within the position threshold and without holding the object. The other three finalists scored **0 of 54** on this joint criterion. This exploratory diagnostic was measured on the development split. A release-aware holdout would be needed to estimate transfer on completed placement. [Development diagnostics](V3_DEV_CASES.md)

**Video supplements.** [Tabletop recovery (a)](../media/flash_c4_seed2290_comparison.mp4) · [Elevated recovery (b)](../media/flash_elevated_gain_s2754.mp4) · [Rejected regression (c)](../media/flash_clear_regression_s3415.mp4) · [Release comparison (d)](../media/flash_release_difference_s2570.mp4)

### LIBERO-Plus follow-up and manual ablation

On 25 locked bowl-to-plate development episodes, the initial controller and two cumulative Flash parameter patches scored 0/25. Flash first aligned the approach with gripper closure and then chose a depth-based bowl-center estimator. The main failure was grasp slip. The subsequent manual 2×2 ablation used the second Flash patch as its reference. The official checker scored each run at 220 and 450 steps. Both horizons gave identical counts.

| Grasp height | 40 mm rim offset | 50 mm rim offset |
| --- | ---: | ---: |
| 958 mm | 0/25 | 0/25 |
| 942 mm | 22/25 | 22/25 |

Lowering the grasp improved success by 88 percentage points at either offset. At the lower height, raising the offset recovered two cases and regressed two. The offset affects both grasp and placement waypoints, so the counts give its combined effect. A separate manual wrist-pose change opened the middle drawer in all three pilot episodes, up from zero. [LIBERO results and videos](../experiments/libero-demo/README.md) · [Ablation and paired records](../experiments/libero-demo/ABLATION.md)

### Formal LIBERO-Plus held-out replication

The same search and selection procedures were applied to bounded parameter changes in two LIBERO-Plus tasks. Each trajectory had seven Flash requests and used 25 development episodes. Separate simulator processes scored the frozen policies on the public benchmark's designated in-distribution holdout, with 25 episodes per policy and task.

| Task | Baseline | Independent (two runs) | Iterative C4 (two runs) | C4 minus independent |
| --- | ---: | --- | --- | ---: |
| Bowl placement | 16/25 | 25/25, 25/25 | 23/25, 25/25 | −4 pp |
| Middle-drawer opening | 7/25 | 7/25, 25/25 | 25/25, 25/25 | +36 pp |

One independent drawer trajectory fell back to its baseline. All four iterative trajectories accepted one patch. Of 56 Flash requests, 47 led to a full candidate evaluation. The provider reported 41,715 tokens. The locked batch comprised 250 simulator rollouts. [Formal LIBERO results](../experiments/libero-rsi/RESULTS_ID.md)

## Limitations

Each task has two runs per procedure. Adaptive reuse of the visible cases makes per-round *p*-values an operational acceptance rule without experiment-wide error control. A zero change in binary outcome can hide trajectory differences. LIBERO evaluated in-distribution holdouts, and out-of-distribution transfer remains open. Both studies use simulation.

## Reproducibility and disclosures

The repository contains the harness, historical data, model and environment versions, and commands for offline verification. The v3 pre-registration and holdout commitment list the frozen decisions. [v3 protocol](PREREGISTRATION_v3.md)

**Individual contributions.** 龚博文 implemented the FetchPickAndPlace task and developed the harness for paired evaluation and C4 gating. 吕韶桐 used the shared harness to implement the LIBERO middle-drawer opening extension. 侯静怡 used the shared harness to implement the LIBERO bowl-to-plate extension.

**Generative AI use.** DeepSeek V4 Pro generated exploratory Fetch controllers. DeepSeek Flash generated formal Fetch code patches and LIBERO parameter proposals. Codex assisted with implementation, experiment execution, analysis, writing, and typesetting.
