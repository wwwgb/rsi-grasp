# Four-minute poster pitch

## 0:00–0:40 · Question and first replay

When a language model has twenty attempts to fix a robot controller, does it do better by keeping validated patches or by starting from the original controller every time?

Play the seven-second Fetch replay. The two controllers see the same scene. A patch that keeps moving toward the object during gripper closure brought the final distance from 19.6 to 2.1 cm. Across all 100 development scenes, that patch fixed 43 failures and caused zero regressions. [Fetch replay](../media/flash_c4_seed2290_comparison.mp4)

## 0:40–1:35 · Matched comparison

Both procedures use DeepSeek Flash, the same initial controller, the same 100 development scenes, and twenty requests per run. Each patch can change up to twenty lines. We count which scenes switch from failure to success and which switch the other way. Iterative C4 carries passing patches forward. Independent sampling starts every proposal from the original controller and picks its best eligible candidate.

## 1:35–2:25 · Fetch holdout results

We ran each procedure twice and scored the locked finalists on 100 fresh scenes. The original controller scored 34%. Independent sampling scored 56% in both runs. Iterative C4 scored 92% and 98%, averaging 39 percentage points higher. The comparison measures the full search procedures, including their ability to produce valid patches. In a separate development diagnostic, the best finalist placed and released in 53 of 54 tabletop scenes. The holdout itself measured final position.

## 2:25–3:35 · LIBERO held-out replication

We repeated the procedure with seven requests per run on bowl placement and middle-drawer opening. We froze the finalists and scored 25 fresh cases per task. On bowl placement, independent sampling averaged 100%, while C4 averaged 96%. On drawer opening, C4 scored 25 out of 25 in both runs. Independent sampling scored 25 in one run and fell back to its seven-success baseline in the other.

If time allows, play the eight-second bowl replay to illustrate why grasp height matters. It comes from the earlier manual ablation. Lowering the grasp from 958 to 942 mm raised development success from zero to 22 of 25. [Bowl replay](../experiments/libero-demo/presentation/dev_000-manual-comparison.mp4) · [Formal LIBERO results](../experiments/libero-rsi/RESULTS_ID.md)

Keep the drawer clip for questions. A manually changed wrist approach opened all three pilot drawers, up from zero. [Drawer replay](../experiments/libero-demo/presentation/dev_052-drawer-comparison.mp4)

## 3:35–4:00 · Scope of the findings

The advantage varied across tasks. Each method has two runs per task, and each iterative LIBERO run retained one patch. The report includes failure replays, cost, and commands for reproducing the comparison tables.

[Course poster and pitch guide](https://nlp-course-cuhksz.github.io/writing-tips.html)
