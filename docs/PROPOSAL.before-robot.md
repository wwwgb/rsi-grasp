# Gated Self-Improvement: does a statistical acceptance test stop an agent from talking itself into regressions?

**Track A · Brief A5 — *Improve a working method under a sealed evaluation* (RSI-Exam)**
Team: `<members>` · Contact: `<email>` · Date: 13 Nov 2026

---

### 1. Question and motivation

A5 asks whether iterative revision that keeps "successful" changes transfers to hidden data. The weak point is the word *successful*: on ~100 evaluation episodes a ±5 pt swing is indistinguishable from a real improvement, so a loop that retains every version whose visible score did not fall is, in effect, retaining coin flips. We ask: **when the acceptance rule is a paired significance test rather than a point estimate, does the visible–hidden gap shrink — and what does it cost in throughput?**

Motivation comes from a pilot on this same task (3 trajectories × 20 rounds, now-discarded seed split): on the sealed split the permissive rule finished **28 pt below** its own starting point (dev −21), the tested rule **26 pt above** it (dev +20). The pilot also falsified our first guess — the two splits collapsed *together*, i.e. bad patches were destructive rather than overfitting — which is why the primary metric below compares *changes* against each split's own baseline instead of the raw dev−sealed difference.

### 2. Closest prior work

RSI-Exam (course brief) — sealed verifier, revision history, cost accounting; we adopt its protocol and define a small task outside text. Darwin Gödel Machine — self-modifying agent whose edits are validated on held-out data. STOP (Zelikman et al., 2023) — recursive self-improvement in which a sandboxed scorer accepts each rewrite, with no significance test. Voyager — self-verification of learned skills. Specification-gaming / reward-hacking literature describes the failure mode we quantify.

### 3. Task and environment

MuJoCo `FetchPickAndPlace`, 50 steps, isotropic observation noise σ = 10 mm — calibrated because the task saturates without it (0 mm → 99 %, 10 mm → 31 %). The artifact under improvement is a 56-line closed-loop grasp controller (code-as-policies); a **frozen** model (`deepseek-v4-pro`, T = 0.8, one call per round) rewrites it. 2 000 candidate episodes are pre-scored by three reference controllers and partitioned by their pass/fail signature into 8 strata, dealt proportionally into four equal 100-episode sets: dev A/B/C (visible) and **sealed**, frozen before round 1 (sha256 `30e484ce…`), unreadable from the loop, read **once** and batched after all runs. Composition is matched by construction; measured spread across the four sets is **0 pt** for all three references. A 20-line diff cap rejects wholesale rewrites before evaluation.

### 4. Baseline

Unmodified controller, no revision: **31 %** on dev A, **31 %** on sealed.

### 5. Proposed change (one)

Add an acceptance gate to the brief's `retain-if-pass` loop. Same candidate stream, three rules:

| Condition | Acceptance rule | Role |
|---|---|---|
| **C3** | accept every candidate | brief's original |
| **C4-crash** | reject only if dev drops > 10 pt | what a practitioner does by eye |
| **C4** | paired exact McNemar over the 100 same-episode outcomes, α = .05, accept only if improved > regressed; reason fed back | this project's claim |

Only the acceptance rule differs. 20 rounds per condition, identical prompt, budget and starting point.

### 6. Primary metric

**Δsealed − Δdev**, each Δ taken against that split's own starting point. Reportable if the sign is stable across the three conditions; the raw dev − sealed difference is not used as a headline number. Secondary: share of accepted changes that lowered sealed by > 1 pt (the project's own measure), peak-to-final sealed give-back, no-op rate (candidates with 0 discordant episodes), and cost per accepted improvement.

### 7. Budget

60 model calls (3 × 20), ≈ 0.7 M completion tokens, **< US$5**; 61 controller evaluations × 11 s ≈ **11 min CPU**; **0 GPU hours**; one sealed read. ≈ 3 h wall clock, 2 person-days including analysis.

### 8. Smaller fallback

If the controller saturates again or patches stop varying: 2 conditions × 10 rounds at σ = 20 mm. If the simulation stack breaks: move the artifact to a code-repair harness on HumanEval+ (82 visible / 82 sealed, EvalPlus augmented tests as the sealed verifier) — gate, protocol and metrics unchanged.

---

*Disclosure. The pilot's numbers come from a discarded seed split and are cited as motivation only; every number in the report will be a new run. Generative-AI statement: the model writes the patches; the authors wrote the prompt, the size cap, the gate and the analysis.*
