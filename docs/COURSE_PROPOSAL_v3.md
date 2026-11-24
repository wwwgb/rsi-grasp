# Do LLM-Generated Robot Policy Patches Transfer?

**CUHK-Shenzhen NLP Final Project · Track A5 · Custom task**

**Team** [Names, student IDs, and course codes]

**Question and motivation.** Given 20 model calls, does iterative repair with a statistical acceptance rule produce a stronger robot grasping policy on unseen scenarios than 20 independent patch attempts? Our pilot's strict acceptance rule retained one useful patch in the first round, followed by 18 revisions that changed no development outcomes. This raises a practical question for LLM coding agents about the value of carrying feedback and code changes forward across rounds.

**Related work.** Code as Policies uses language models to generate executable robot controllers. RSI-Exam frames iterative research as improvement under a resource cap with a hidden evaluator. Our study applies that protocol to language-guided policy repair and compares two search procedures with the same simulator and acceptance criterion. [Code as Policies](https://arxiv.org/abs/2209.07753) · [RSI-Exam](https://rsi-exam.ai/)

**Environment and evaluation.** MuJoCo FetchPickAndPlace defines binary success for a tabletop grasp and placement task under 10 mm observation noise. Both procedures use the same 100 visible scenarios and start from CaPV0. An independently sampled set of 100 new scenarios is committed by hash before generation. A separate final scoring step evaluates the baseline and the locked finalists.

**Baseline and proposed comparison.** Independent sampling produces every patch from the initial controller and failure report. It returns the highest-scoring patch that clears a paired exact McNemar gate, with ties resolved by the earliest round. Iterative repair updates the current controller after each accepted patch and sees prior rejection feedback. Each proposal has the same 20-line edit limit. We compare the two procedures as a whole.

**Primary outcome.** Report each run's gain in held-out success rate over CaPV0 and summarize the two runs per procedure. Also report the development–held-out gap, unchanged development outcomes, tokens, runtime, and a representative failure trace.

**Budget and fallback.** Two runs per procedure and 20 requests per run require 80 API calls and CPU-only simulation. If resources force a change before generation, use 10 requests per run for both procedures, retain both repetitions, and record the protocol change before starting. A documented negative result still answers the comparison.

[Course guide](https://nlp-course-cuhksz.github.io/final-project.html) · [Pre-registered protocol](PREREGISTRATION_v3.md)
