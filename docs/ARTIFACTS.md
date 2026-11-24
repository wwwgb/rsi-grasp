# 项目产物总清单

下方可按类别展开历史共享区逐文件清单。更新后的报告、海报、LIBERO 数据和展示素材见 [课程交付清单](DELIVERABLES.md)。私有区清单位于本机 `.rsi-private/ARTIFACTS_LOCAL.md`。

## 优先使用

| 产物 | 作用 |
| --- | --- |
| [期末报告 PDF](../output/pdf/rsi-final-report.pdf) · [英文工作稿](COURSE_REPORT_DRAFT.md) | Fetch 正式结果、LIBERO 负结果与参数消融、案例图及 7 段录像附件。 |
| [A2 海报 PDF](../output/pdf/rsi-poster.pdf) · [LaTeX 构建脚本](latex/build.sh) | 可打印海报及重新编译报告与海报的入口。 |
| [一页提案通用稿](COURSE_PROPOSAL_v3.md) · [PDF 预览](../output/pdf/rsi-grasp-v3-course-proposal.pdf) | 通用可编辑材料。本地含组员信息的提交版在私有区。 |
| [海报展示讲稿](POSTER_PITCH_DRAFT.md) · [场景录像索引](MEDIA.md) | 四分钟口头讲稿和按用途选片的入口。 |
| [正式 Flash 结果](RESULTS_v3.md) · [围绕松爪的案例分析](V3_DEV_CASES.md) | 主结果、预算、松爪诊断和案例数字。 |
| [报告四场景图](../figures/fig_v3_flash_replays.png) · [排版用 PDF](../output/pdf/rsi-flash-simulation-replays.pdf) | 展示两个改进样例、一个被拒样例及一个同分不同松爪的样例。 |
| [Flash 成绩图](../figures/fig_v3_flash_gains.pdf) | 对比两组四条轨迹的练习与密封成绩增益。 |
| [正式实验归档](../experiments/v3-flash/README.md) · [历史复现指南](../START_HERE.md) | 核验正式结果并复现历史对照。 |
| [LIBERO 扩展指南](LIBERO_EXTENSION.md) · [评测入口](../code/libero_compare.py) | 接入四任务仿真，配对比较策略并导出开发集反馈和域外结果。 |
| [LIBERO 展示实验](../experiments/libero-demo/README.md) · [参数消融](../experiments/libero-demo/ABLATION.md) | 两轮 Flash 对照、人工消融、逐回合结果与 3 段对比录像。 |

## 清理记录

已将 **144 个条目**移到 macOS 废纸篓，约释放 **29 MiB** 的工作区占用。清理包括 128 个与原件逐字节相同的评测源码副本、录像逐帧缓存和预览、冒烟与续跑试验输出、正式归档中已有的两份诊断副本、4 份旧提案编辑备份、被替换的演示视频及终帧，以及 Finder 缓存。完整清理路径保存在本机私有清单。历史追踪、候选原件、正式 Flash 证据和私有提交材料均可在各自索引中找到。

## 共享区逐文件清单

<details>

<summary>报告、提案与实验文档（27 项）</summary>

| 文件 | 作用 |
| --- | --- |
| [docs/ARTIFACTS.md](../docs/ARTIFACTS.md) | 本项目的用途导航、清理说明和共享区逐文件索引。 |
| [docs/CHANGES.md](../docs/CHANGES.md) | 历史协议、评测和结果口径的修改记录。 |
| [docs/COURSE_PROPOSAL_v3.md](../docs/COURSE_PROPOSAL_v3.md) | 当前英文一页提案的可编辑通用稿。 |
| [docs/COURSE_REPORT_DRAFT.md](../docs/COURSE_REPORT_DRAFT.md) | 英文期末报告工作稿，含正式结果表、四组案例图及录像补充链接。 |
| [docs/MEDIA.md](../docs/MEDIA.md) | 正式与历史回放的索引，记录配置、种子及选取理由。 |
| [docs/POSTER_PITCH_DRAFT.md](../docs/POSTER_PITCH_DRAFT.md) | 四分钟海报展示讲稿，含播片和结果解释的顺序。 |
| [docs/PREREGISTRATION.md](../docs/PREREGISTRATION.md) | 早期 v1 探索实验的预注册。 |
| [docs/PREREGISTRATION_v2.md](../docs/PREREGISTRATION_v2.md) | 历史 v2 门控比较的预注册、判据和分析顺序。 |
| [docs/PREREGISTRATION_v3.md](../docs/PREREGISTRATION_v3.md) | 正式实验协议、Flash 修订及密封评分流程。 |
| [docs/PROJECT_PLAN.md](../docs/PROJECT_PLAN.md) | 课程时间表、后续研究问题和实验预算计划。 |
| [docs/PROPOSAL.md](../docs/PROPOSAL.md) | 历史英文提案的可编辑原稿。 |
| [docs/PROPOSAL.pdf](../docs/PROPOSAL.pdf) | 历史英文提案的归档版式。 |
| [docs/PROPOSAL_EDIT_NOTES.md](../docs/PROPOSAL_EDIT_NOTES.md) | 历史提案的修改理由、旧稿恢复提示与写作记录。 |
| [docs/PROPOSAL_bilingual.md](../docs/PROPOSAL_bilingual.md) | 历史双语提案的可编辑原稿。 |
| [docs/PROPOSAL_bilingual.pdf](../docs/PROPOSAL_bilingual.pdf) | 历史双语提案的归档版式。 |
| [docs/README.md](../docs/README.md) | 早期实验目录说明和协议入口。 |
| [docs/RESULTS.md](../docs/RESULTS.md) | 早期 v1 结果与失败分析，记录协议改进的起点。 |
| [docs/RESULTS_ERRATUM.md](../docs/RESULTS_ERRATUM.md) | 说明历史有害补丁计数为何按整数成功数更正。 |
| [docs/RESULTS_v2.md](../docs/RESULTS_v2.md) | 历史 v2 门控比较的实验解释与局限。 |
| [docs/RESULTS_v3.md](../docs/RESULTS_v3.md) | 正式 Flash 四条轨迹的主表、耗时、生成预算和成本。 |
| [docs/LIBERO_EXTENSION.md](LIBERO_EXTENSION.md) | LIBERO 启动、策略接入及下一轮实验协议。 |
| [docs/V3_BILLING_INTERRUPTION.md](../docs/V3_BILLING_INTERRUPTION.md) | 初始 Pro 中断的审计说明和同模型恢复规则。 |
| [docs/V3_DEV_CASES.md](../docs/V3_DEV_CASES.md) | Flash 与探索性 Pro 的抓取、松爪和无成败翻转案例。 |
| [docs/V3_HOLDOUT.json](../docs/V3_HOLDOUT.json) | 公开的密封集哈希、题量和练习集哈希。 |
| [docs/latex/build.sh](../docs/latex/build.sh) | 编译两份 PDF，并将四段 MP4 回放嵌入报告。 |
| [docs/latex/rsi-final-report.tex](../docs/latex/rsi-final-report.tex) | 可编辑的英文报告 LaTeX 正文、数据表、插图与文献。 |
| [docs/latex/rsi-poster.tex](../docs/latex/rsi-poster.tex) | 可编辑的 A2 竖版海报 LaTeX 版式与文字。 |
| [docs/latex/team.tex](../docs/latex/team.tex) | 报告与海报共用的作者姓名及中文字体设置。 |

</details>

<details>

<summary>图表、录像和排版输出（19 项）</summary>

| 文件 | 作用 |
| --- | --- |
| [figures/fig_bars_v2.png](../figures/fig_bars_v2.png) | 历史 v2 各门控条件的成绩汇总图。 |
| [figures/fig_panels_v2.png](../figures/fig_panels_v2.png) | 历史 v2 多条件的迭代轨迹对照图。 |
| [figures/fig_v3_flash_gains.pdf](../figures/fig_v3_flash_gains.pdf) | 正式 Flash 练习与密封考卷增益图。 |
| [figures/fig_v3_flash_replays.png](../figures/fig_v3_flash_replays.png) | 报告 Figure 2，含四组并排仿真终帧。 |
| [media/bad_c3_r03_lost_s2121.mp4](../media/bad_c3_r03_lost_s2121.mp4) | v2 反例，整体分数上升时仍可能有单题退步。 |
| [media/bad_c4crash_r08_lost_s2121.mp4](../media/bad_c4crash_r08_lost_s2121.mp4) | v2 回滚反例，旧阈值条件拒绝的失败场景。 |
| [media/flash_c4_seed2290_comparison.mp4](../media/flash_c4_seed2290_comparison.mp4) | 可播放的并排录像。正式 Flash 桌面成功翻转，展示改动前后及松爪。 |
| [media/flash_c4_seed2290_comparison.png](../media/flash_c4_seed2290_comparison.png) | 可嵌入文档的并排终帧。正式 Flash 桌面成功翻转，展示改动前后及松爪。 |
| [media/flash_clear_regression_s3415.mp4](../media/flash_clear_regression_s3415.mp4) | 可播放的并排录像。正式 Flash 拒绝案例，标出候选留在桌上的方块。 |
| [media/flash_clear_regression_s3415.png](../media/flash_clear_regression_s3415.png) | 可嵌入文档的并排终帧。正式 Flash 拒绝案例，标出候选留在桌上的方块。 |
| [media/flash_elevated_gain_s2754.mp4](../media/flash_elevated_gain_s2754.mp4) | 可播放的并排录像。正式 Flash 悬空目标恢复，展示被接受的补丁。 |
| [media/flash_elevated_gain_s2754.png](../media/flash_elevated_gain_s2754.png) | 可嵌入文档的并排终帧。正式 Flash 悬空目标恢复，展示被接受的补丁。 |
| [media/flash_release_difference_s2570.mp4](../media/flash_release_difference_s2570.mp4) | 可播放的并排录像。正式 Flash 两个最终策略的位置同分、松爪不同案例。 |
| [media/flash_release_difference_s2570.png](../media/flash_release_difference_s2570.png) | 可嵌入文档的并排终帧。正式 Flash 两个最终策略的位置同分、松爪不同案例。 |
| [media/good_c4_r01_gained_s2114.mp4](../media/good_c4_r01_gained_s2114.mp4) | v2 正例，严格门控接受的成功翻转。 |
| [output/pdf/rsi-final-report.pdf](../output/pdf/rsi-final-report.pdf) | 期末英文报告 PDF，包含结果图、四场景图与四个回放附件。 |
| [output/pdf/rsi-flash-simulation-replays.pdf](../output/pdf/rsi-flash-simulation-replays.pdf) | 报告 Figure 2 的独立排版版 PDF，便于导入报告排版工具。 |
| [output/pdf/rsi-grasp-v3-course-proposal.pdf](../output/pdf/rsi-grasp-v3-course-proposal.pdf) | 通用一页英文提案的版式预览。 |
| [output/pdf/rsi-poster.pdf](../output/pdf/rsi-poster.pdf) | A2 竖版海报 PDF，含实验设计、主结果与仿真图。 |

</details>

<details>

<summary>正式 Flash 复现归档（18 项）</summary>

| 文件 | 作用 |
| --- | --- |
| [experiments/v3-flash/README.md](../experiments/v3-flash/README.md) | 正式 Flash 证据包的结构和无 API 核验命令。 |
| [experiments/v3-flash/development_metrics.json](../experiments/v3-flash/development_metrics.json) | 开发集上用于展示的原始对照诊断统计。 |
| [experiments/v3-flash/finalist_development_metrics.json](../experiments/v3-flash/finalist_development_metrics.json) | 四个锁定策略在桌面练习题上的位置与松爪诊断。 |
| [experiments/v3-flash/finalists.json](../experiments/v3-flash/finalists.json) | 最终策略锁定清单、源码哈希、选中轮次和练习分数。 |
| [experiments/v3-flash/holdout_read.json](../experiments/v3-flash/holdout_read.json) | 正式密封卷的一次性评测回执。 |
| [experiments/v3-flash/outbox/v3_independent_1_final.py](../experiments/v3-flash/outbox/v3_independent_1_final.py) | 该条正式 Flash 轨迹的锁定策略源码，密封评分使用此版本。 |
| [experiments/v3-flash/outbox/v3_independent_2_final.py](../experiments/v3-flash/outbox/v3_independent_2_final.py) | 该条正式 Flash 轨迹的锁定策略源码，密封评分使用此版本。 |
| [experiments/v3-flash/outbox/v3_iterative_1_final.py](../experiments/v3-flash/outbox/v3_iterative_1_final.py) | 该条正式 Flash 轨迹的锁定策略源码，密封评分使用此版本。 |
| [experiments/v3-flash/outbox/v3_iterative_2_final.py](../experiments/v3-flash/outbox/v3_iterative_2_final.py) | 该条正式 Flash 轨迹的锁定策略源码，密封评分使用此版本。 |
| [experiments/v3-flash/runs/v3_independent_1/summary.json](../experiments/v3-flash/runs/v3_independent_1/summary.json) | 该次运行的配置、最终策略、成功率与用量汇总。 |
| [experiments/v3-flash/runs/v3_independent_1/trace.jsonl](../experiments/v3-flash/runs/v3_independent_1/trace.jsonl) | 逐轮决定、逐题成败、候选源码及可用的用量数据。 |
| [experiments/v3-flash/runs/v3_independent_2/summary.json](../experiments/v3-flash/runs/v3_independent_2/summary.json) | 该次运行的配置、最终策略、成功率与用量汇总。 |
| [experiments/v3-flash/runs/v3_independent_2/trace.jsonl](../experiments/v3-flash/runs/v3_independent_2/trace.jsonl) | 逐轮决定、逐题成败、候选源码及可用的用量数据。 |
| [experiments/v3-flash/runs/v3_iterative_1/summary.json](../experiments/v3-flash/runs/v3_iterative_1/summary.json) | 该次运行的配置、最终策略、成功率与用量汇总。 |
| [experiments/v3-flash/runs/v3_iterative_1/trace.jsonl](../experiments/v3-flash/runs/v3_iterative_1/trace.jsonl) | 逐轮决定、逐题成败、候选源码及可用的用量数据。 |
| [experiments/v3-flash/runs/v3_iterative_2/summary.json](../experiments/v3-flash/runs/v3_iterative_2/summary.json) | 该次运行的配置、最终策略、成功率与用量汇总。 |
| [experiments/v3-flash/runs/v3_iterative_2/trace.jsonl](../experiments/v3-flash/runs/v3_iterative_2/trace.jsonl) | 逐轮决定、逐题成败、候选源码及可用的用量数据。 |
| [experiments/v3-flash/sealed_results.json](../experiments/v3-flash/sealed_results.json) | 正式 Flash 密封成绩、增益、花费统计输入及哈希。 |

</details>

<details>

<summary>历史策略源码（163 项）</summary>

| 文件 | 作用 |
| --- | --- |
| [code/outbox/_retained_v2_c3_r01.py](../code/outbox/_retained_v2_c3_r01.py) | 回放用的接受前保留策略快照，可与候选在同一种子上对照。 |
| [code/outbox/_retained_v2_c3_r03.py](../code/outbox/_retained_v2_c3_r03.py) | 回放用的接受前保留策略快照，可与候选在同一种子上对照。 |
| [code/outbox/_retained_v2_c3_r19.py](../code/outbox/_retained_v2_c3_r19.py) | 回放用的接受前保留策略快照，可与候选在同一种子上对照。 |
| [code/outbox/_retained_v2_c4_r01.py](../code/outbox/_retained_v2_c4_r01.py) | 回放用的接受前保留策略快照，可与候选在同一种子上对照。 |
| [code/outbox/_retained_v2_c4_r06.py](../code/outbox/_retained_v2_c4_r06.py) | 回放用的接受前保留策略快照，可与候选在同一种子上对照。 |
| [code/outbox/_retained_v2_c4crash_r08.py](../code/outbox/_retained_v2_c4crash_r08.py) | 回放用的接受前保留策略快照，可与候选在同一种子上对照。 |
| [code/outbox/_retained_v2_c4crash_r09.py](../code/outbox/_retained_v2_c4crash_r09.py) | 回放用的接受前保留策略快照，可与候选在同一种子上对照。 |
| [code/outbox/_retained_v2_c4crash_r11.py](../code/outbox/_retained_v2_c4crash_r11.py) | 回放用的接受前保留策略快照，可与候选在同一种子上对照。 |
| [code/outbox/_t_final.py](../code/outbox/_t_final.py) | 对应历史轨迹终局保留的策略源码，可用于单独复评。 |
| [code/outbox/cap_off_final.py](../code/outbox/cap_off_final.py) | 对应历史轨迹终局保留的策略源码，可用于单独复评。 |
| [code/outbox/cap_off_r01.py](../code/outbox/cap_off_r01.py) | 原复现包附带的历史冒烟、规模闸探索或验证策略源码。 |
| [code/outbox/cap_off_r02.py](../code/outbox/cap_off_r02.py) | 原复现包附带的历史冒烟、规模闸探索或验证策略源码。 |
| [code/outbox/cap_on_final.py](../code/outbox/cap_on_final.py) | 对应历史轨迹终局保留的策略源码，可用于单独复评。 |
| [code/outbox/captest.py](../code/outbox/captest.py) | 原复现包附带的历史冒烟、规模闸探索或验证策略源码。 |
| [code/outbox/http_smoke2_final.py](../code/outbox/http_smoke2_final.py) | 对应历史轨迹终局保留的策略源码，可用于单独复评。 |
| [code/outbox/m_c3_final.py](../code/outbox/m_c3_final.py) | 对应历史轨迹终局保留的策略源码，可用于单独复评。 |
| [code/outbox/m_c3_r01.py](../code/outbox/m_c3_r01.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c3_r02.py](../code/outbox/m_c3_r02.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c3_r03.py](../code/outbox/m_c3_r03.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c3_r04.py](../code/outbox/m_c3_r04.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c3_r05.py](../code/outbox/m_c3_r05.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c3_r06.py](../code/outbox/m_c3_r06.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c3_r07.py](../code/outbox/m_c3_r07.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c3_r08.py](../code/outbox/m_c3_r08.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c3_r09.py](../code/outbox/m_c3_r09.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c3_r10.py](../code/outbox/m_c3_r10.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c3_r11.py](../code/outbox/m_c3_r11.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c3_r12.py](../code/outbox/m_c3_r12.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c3_r13.py](../code/outbox/m_c3_r13.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c3_r14.py](../code/outbox/m_c3_r14.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c3_r15.py](../code/outbox/m_c3_r15.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c3_r16.py](../code/outbox/m_c3_r16.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c3_r17.py](../code/outbox/m_c3_r17.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c3_r18.py](../code/outbox/m_c3_r18.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c3_r19.py](../code/outbox/m_c3_r19.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c3_r20.py](../code/outbox/m_c3_r20.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4_final.py](../code/outbox/m_c4_final.py) | 对应历史轨迹终局保留的策略源码，可用于单独复评。 |
| [code/outbox/m_c4_r01.py](../code/outbox/m_c4_r01.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4_r02.py](../code/outbox/m_c4_r02.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4_r03.py](../code/outbox/m_c4_r03.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4_r04.py](../code/outbox/m_c4_r04.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4_r05.py](../code/outbox/m_c4_r05.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4_r06.py](../code/outbox/m_c4_r06.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4_r07.py](../code/outbox/m_c4_r07.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4_r08.py](../code/outbox/m_c4_r08.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4_r09.py](../code/outbox/m_c4_r09.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4_r10.py](../code/outbox/m_c4_r10.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4_r11.py](../code/outbox/m_c4_r11.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4_r12.py](../code/outbox/m_c4_r12.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4_r13.py](../code/outbox/m_c4_r13.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4_r14.py](../code/outbox/m_c4_r14.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4_r15.py](../code/outbox/m_c4_r15.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4_r16.py](../code/outbox/m_c4_r16.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4_r17.py](../code/outbox/m_c4_r17.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4_r18.py](../code/outbox/m_c4_r18.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4_r19.py](../code/outbox/m_c4_r19.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4_r20.py](../code/outbox/m_c4_r20.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4crash_final.py](../code/outbox/m_c4crash_final.py) | 对应历史轨迹终局保留的策略源码，可用于单独复评。 |
| [code/outbox/m_c4crash_r01.py](../code/outbox/m_c4crash_r01.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4crash_r02.py](../code/outbox/m_c4crash_r02.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4crash_r03.py](../code/outbox/m_c4crash_r03.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4crash_r04.py](../code/outbox/m_c4crash_r04.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4crash_r05.py](../code/outbox/m_c4crash_r05.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4crash_r06.py](../code/outbox/m_c4crash_r06.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4crash_r07.py](../code/outbox/m_c4crash_r07.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4crash_r08.py](../code/outbox/m_c4crash_r08.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4crash_r09.py](../code/outbox/m_c4crash_r09.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4crash_r10.py](../code/outbox/m_c4crash_r10.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4crash_r11.py](../code/outbox/m_c4crash_r11.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4crash_r12.py](../code/outbox/m_c4crash_r12.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4crash_r13.py](../code/outbox/m_c4crash_r13.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4crash_r14.py](../code/outbox/m_c4crash_r14.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4crash_r15.py](../code/outbox/m_c4crash_r15.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4crash_r16.py](../code/outbox/m_c4crash_r16.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4crash_r17.py](../code/outbox/m_c4crash_r17.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4crash_r18.py](../code/outbox/m_c4crash_r18.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4crash_r19.py](../code/outbox/m_c4crash_r19.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/m_c4crash_r20.py](../code/outbox/m_c4crash_r20.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/real_c4_smoke_final.py](../code/outbox/real_c4_smoke_final.py) | 对应历史轨迹终局保留的策略源码，可用于单独复评。 |
| [code/outbox/real_c4_smoke_r01.py](../code/outbox/real_c4_smoke_r01.py) | 原复现包附带的历史冒烟、规模闸探索或验证策略源码。 |
| [code/outbox/real_c4_smoke_r02.py](../code/outbox/real_c4_smoke_r02.py) | 原复现包附带的历史冒烟、规模闸探索或验证策略源码。 |
| [code/outbox/real_c4_smoke_r03.py](../code/outbox/real_c4_smoke_r03.py) | 原复现包附带的历史冒烟、规模闸探索或验证策略源码。 |
| [code/outbox/smoke_c3_final.py](../code/outbox/smoke_c3_final.py) | 对应历史轨迹终局保留的策略源码，可用于单独复评。 |
| [code/outbox/smoke_c3_r01.py](../code/outbox/smoke_c3_r01.py) | 原复现包附带的历史冒烟、规模闸探索或验证策略源码。 |
| [code/outbox/smoke_c3_r02.py](../code/outbox/smoke_c3_r02.py) | 原复现包附带的历史冒烟、规模闸探索或验证策略源码。 |
| [code/outbox/smoke_c3_r03.py](../code/outbox/smoke_c3_r03.py) | 原复现包附带的历史冒烟、规模闸探索或验证策略源码。 |
| [code/outbox/smoke_c3_r04.py](../code/outbox/smoke_c3_r04.py) | 原复现包附带的历史冒烟、规模闸探索或验证策略源码。 |
| [code/outbox/smoke_c3_r05.py](../code/outbox/smoke_c3_r05.py) | 原复现包附带的历史冒烟、规模闸探索或验证策略源码。 |
| [code/outbox/smoke_c3_r06.py](../code/outbox/smoke_c3_r06.py) | 原复现包附带的历史冒烟、规模闸探索或验证策略源码。 |
| [code/outbox/smoke_c3_r07.py](../code/outbox/smoke_c3_r07.py) | 原复现包附带的历史冒烟、规模闸探索或验证策略源码。 |
| [code/outbox/smoke_c3_r08.py](../code/outbox/smoke_c3_r08.py) | 原复现包附带的历史冒烟、规模闸探索或验证策略源码。 |
| [code/outbox/smoke_c4_final.py](../code/outbox/smoke_c4_final.py) | 对应历史轨迹终局保留的策略源码，可用于单独复评。 |
| [code/outbox/smoke_c4_r01.py](../code/outbox/smoke_c4_r01.py) | 原复现包附带的历史冒烟、规模闸探索或验证策略源码。 |
| [code/outbox/smoke_c4_r02.py](../code/outbox/smoke_c4_r02.py) | 原复现包附带的历史冒烟、规模闸探索或验证策略源码。 |
| [code/outbox/smoke_c4_r03.py](../code/outbox/smoke_c4_r03.py) | 原复现包附带的历史冒烟、规模闸探索或验证策略源码。 |
| [code/outbox/smoke_c4_r04.py](../code/outbox/smoke_c4_r04.py) | 原复现包附带的历史冒烟、规模闸探索或验证策略源码。 |
| [code/outbox/smoke_c4_r05.py](../code/outbox/smoke_c4_r05.py) | 原复现包附带的历史冒烟、规模闸探索或验证策略源码。 |
| [code/outbox/smoke_c4_r06.py](../code/outbox/smoke_c4_r06.py) | 原复现包附带的历史冒烟、规模闸探索或验证策略源码。 |
| [code/outbox/smoke_c4_r07.py](../code/outbox/smoke_c4_r07.py) | 原复现包附带的历史冒烟、规模闸探索或验证策略源码。 |
| [code/outbox/smoke_c4_r08.py](../code/outbox/smoke_c4_r08.py) | 原复现包附带的历史冒烟、规模闸探索或验证策略源码。 |
| [code/outbox/v2_c3_final.py](../code/outbox/v2_c3_final.py) | 对应历史轨迹终局保留的策略源码，可用于单独复评。 |
| [code/outbox/v2_c3_r01.py](../code/outbox/v2_c3_r01.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c3_r02.py](../code/outbox/v2_c3_r02.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c3_r03.py](../code/outbox/v2_c3_r03.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c3_r04.py](../code/outbox/v2_c3_r04.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c3_r05.py](../code/outbox/v2_c3_r05.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c3_r06.py](../code/outbox/v2_c3_r06.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c3_r07.py](../code/outbox/v2_c3_r07.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c3_r08.py](../code/outbox/v2_c3_r08.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c3_r09.py](../code/outbox/v2_c3_r09.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c3_r10.py](../code/outbox/v2_c3_r10.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c3_r11.py](../code/outbox/v2_c3_r11.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c3_r12.py](../code/outbox/v2_c3_r12.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c3_r13.py](../code/outbox/v2_c3_r13.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c3_r14.py](../code/outbox/v2_c3_r14.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c3_r15.py](../code/outbox/v2_c3_r15.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c3_r16.py](../code/outbox/v2_c3_r16.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c3_r17.py](../code/outbox/v2_c3_r17.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c3_r18.py](../code/outbox/v2_c3_r18.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c3_r19.py](../code/outbox/v2_c3_r19.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c3_r20.py](../code/outbox/v2_c3_r20.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4_final.py](../code/outbox/v2_c4_final.py) | 对应历史轨迹终局保留的策略源码，可用于单独复评。 |
| [code/outbox/v2_c4_r01.py](../code/outbox/v2_c4_r01.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4_r02.py](../code/outbox/v2_c4_r02.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4_r03.py](../code/outbox/v2_c4_r03.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4_r04.py](../code/outbox/v2_c4_r04.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4_r05.py](../code/outbox/v2_c4_r05.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4_r06.py](../code/outbox/v2_c4_r06.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4_r07.py](../code/outbox/v2_c4_r07.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4_r08.py](../code/outbox/v2_c4_r08.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4_r09.py](../code/outbox/v2_c4_r09.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4_r10.py](../code/outbox/v2_c4_r10.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4_r11.py](../code/outbox/v2_c4_r11.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4_r12.py](../code/outbox/v2_c4_r12.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4_r13.py](../code/outbox/v2_c4_r13.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4_r14.py](../code/outbox/v2_c4_r14.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4_r15.py](../code/outbox/v2_c4_r15.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4_r16.py](../code/outbox/v2_c4_r16.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4_r17.py](../code/outbox/v2_c4_r17.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4_r18.py](../code/outbox/v2_c4_r18.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4_r19.py](../code/outbox/v2_c4_r19.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4_r20.py](../code/outbox/v2_c4_r20.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4crash_final.py](../code/outbox/v2_c4crash_final.py) | 对应历史轨迹终局保留的策略源码，可用于单独复评。 |
| [code/outbox/v2_c4crash_r01.py](../code/outbox/v2_c4crash_r01.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4crash_r02.py](../code/outbox/v2_c4crash_r02.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4crash_r03.py](../code/outbox/v2_c4crash_r03.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4crash_r04.py](../code/outbox/v2_c4crash_r04.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4crash_r05.py](../code/outbox/v2_c4crash_r05.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4crash_r06.py](../code/outbox/v2_c4crash_r06.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4crash_r07.py](../code/outbox/v2_c4crash_r07.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4crash_r08.py](../code/outbox/v2_c4crash_r08.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4crash_r09.py](../code/outbox/v2_c4crash_r09.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4crash_r10.py](../code/outbox/v2_c4crash_r10.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4crash_r11.py](../code/outbox/v2_c4crash_r11.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4crash_r12.py](../code/outbox/v2_c4crash_r12.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4crash_r13.py](../code/outbox/v2_c4crash_r13.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4crash_r14.py](../code/outbox/v2_c4crash_r14.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4crash_r15.py](../code/outbox/v2_c4crash_r15.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4crash_r16.py](../code/outbox/v2_c4crash_r16.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4crash_r17.py](../code/outbox/v2_c4crash_r17.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4crash_r18.py](../code/outbox/v2_c4crash_r18.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4crash_r19.py](../code/outbox/v2_c4crash_r19.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |
| [code/outbox/v2_c4crash_r20.py](../code/outbox/v2_c4crash_r20.py) | 对应历史运行及轮次的候选策略源码，用于仿真复评与对比回放。 |

</details>

<details>

<summary>历史运行记录（259 项）</summary>

| 文件 | 作用 |
| --- | --- |
| [code/runs/m_c3/prompt_r01.md](../code/runs/m_c3/prompt_r01.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c3/prompt_r02.md](../code/runs/m_c3/prompt_r02.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c3/prompt_r03.md](../code/runs/m_c3/prompt_r03.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c3/prompt_r04.md](../code/runs/m_c3/prompt_r04.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c3/prompt_r05.md](../code/runs/m_c3/prompt_r05.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c3/prompt_r06.md](../code/runs/m_c3/prompt_r06.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c3/prompt_r07.md](../code/runs/m_c3/prompt_r07.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c3/prompt_r08.md](../code/runs/m_c3/prompt_r08.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c3/prompt_r09.md](../code/runs/m_c3/prompt_r09.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c3/prompt_r10.md](../code/runs/m_c3/prompt_r10.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c3/prompt_r11.md](../code/runs/m_c3/prompt_r11.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c3/prompt_r12.md](../code/runs/m_c3/prompt_r12.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c3/prompt_r13.md](../code/runs/m_c3/prompt_r13.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c3/prompt_r14.md](../code/runs/m_c3/prompt_r14.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c3/prompt_r15.md](../code/runs/m_c3/prompt_r15.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c3/prompt_r16.md](../code/runs/m_c3/prompt_r16.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c3/prompt_r17.md](../code/runs/m_c3/prompt_r17.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c3/prompt_r18.md](../code/runs/m_c3/prompt_r18.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c3/prompt_r19.md](../code/runs/m_c3/prompt_r19.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c3/prompt_r20.md](../code/runs/m_c3/prompt_r20.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c3/raw_r01.txt.try0.txt](../code/runs/m_c3/raw_r01.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c3/raw_r02.txt.try0.txt](../code/runs/m_c3/raw_r02.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c3/raw_r03.txt.try0.txt](../code/runs/m_c3/raw_r03.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c3/raw_r04.txt.try0.txt](../code/runs/m_c3/raw_r04.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c3/raw_r05.txt.try0.txt](../code/runs/m_c3/raw_r05.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c3/raw_r06.txt.try0.txt](../code/runs/m_c3/raw_r06.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c3/raw_r07.txt.try0.txt](../code/runs/m_c3/raw_r07.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c3/raw_r08.txt.try0.txt](../code/runs/m_c3/raw_r08.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c3/raw_r09.txt.try0.txt](../code/runs/m_c3/raw_r09.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c3/raw_r10.txt.try0.txt](../code/runs/m_c3/raw_r10.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c3/raw_r11.txt.try0.txt](../code/runs/m_c3/raw_r11.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c3/raw_r12.txt.try0.txt](../code/runs/m_c3/raw_r12.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c3/raw_r13.txt.try0.txt](../code/runs/m_c3/raw_r13.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c3/raw_r14.txt.try0.txt](../code/runs/m_c3/raw_r14.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c3/raw_r15.txt.try0.txt](../code/runs/m_c3/raw_r15.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c3/raw_r16.txt.try0.txt](../code/runs/m_c3/raw_r16.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c3/raw_r17.txt.try0.txt](../code/runs/m_c3/raw_r17.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c3/raw_r18.txt.try0.txt](../code/runs/m_c3/raw_r18.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c3/raw_r19.txt.try0.txt](../code/runs/m_c3/raw_r19.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c3/raw_r20.txt.try0.txt](../code/runs/m_c3/raw_r20.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c3/sealed_scores.json](../code/runs/m_c3/sealed_scores.json) | 历史密封卷的候选成绩和改动分类。 |
| [code/runs/m_c3/summary.json](../code/runs/m_c3/summary.json) | 该次运行的配置、最终策略、成功率与用量汇总。 |
| [code/runs/m_c3/trace.jsonl](../code/runs/m_c3/trace.jsonl) | 逐轮决定、逐题成败、候选源码及可用的用量数据。 |
| [code/runs/m_c4/prompt_r01.md](../code/runs/m_c4/prompt_r01.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4/prompt_r02.md](../code/runs/m_c4/prompt_r02.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4/prompt_r03.md](../code/runs/m_c4/prompt_r03.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4/prompt_r04.md](../code/runs/m_c4/prompt_r04.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4/prompt_r05.md](../code/runs/m_c4/prompt_r05.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4/prompt_r06.md](../code/runs/m_c4/prompt_r06.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4/prompt_r07.md](../code/runs/m_c4/prompt_r07.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4/prompt_r08.md](../code/runs/m_c4/prompt_r08.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4/prompt_r09.md](../code/runs/m_c4/prompt_r09.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4/prompt_r10.md](../code/runs/m_c4/prompt_r10.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4/prompt_r11.md](../code/runs/m_c4/prompt_r11.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4/prompt_r12.md](../code/runs/m_c4/prompt_r12.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4/prompt_r13.md](../code/runs/m_c4/prompt_r13.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4/prompt_r14.md](../code/runs/m_c4/prompt_r14.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4/prompt_r15.md](../code/runs/m_c4/prompt_r15.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4/prompt_r16.md](../code/runs/m_c4/prompt_r16.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4/prompt_r17.md](../code/runs/m_c4/prompt_r17.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4/prompt_r18.md](../code/runs/m_c4/prompt_r18.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4/prompt_r19.md](../code/runs/m_c4/prompt_r19.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4/prompt_r20.md](../code/runs/m_c4/prompt_r20.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4/raw_r01.txt.try0.txt](../code/runs/m_c4/raw_r01.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4/raw_r02.txt.try0.txt](../code/runs/m_c4/raw_r02.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4/raw_r03.txt.try0.txt](../code/runs/m_c4/raw_r03.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4/raw_r04.txt.try0.txt](../code/runs/m_c4/raw_r04.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4/raw_r05.txt.try0.txt](../code/runs/m_c4/raw_r05.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4/raw_r06.txt.try0.txt](../code/runs/m_c4/raw_r06.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4/raw_r07.txt.try0.txt](../code/runs/m_c4/raw_r07.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4/raw_r08.txt.try0.txt](../code/runs/m_c4/raw_r08.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4/raw_r09.txt.try0.txt](../code/runs/m_c4/raw_r09.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4/raw_r10.txt.try0.txt](../code/runs/m_c4/raw_r10.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4/raw_r11.txt.try0.txt](../code/runs/m_c4/raw_r11.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4/raw_r12.txt.try0.txt](../code/runs/m_c4/raw_r12.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4/raw_r13.txt.try0.txt](../code/runs/m_c4/raw_r13.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4/raw_r14.txt.try0.txt](../code/runs/m_c4/raw_r14.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4/raw_r15.txt.try0.txt](../code/runs/m_c4/raw_r15.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4/raw_r16.txt.try0.txt](../code/runs/m_c4/raw_r16.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4/raw_r17.txt.try0.txt](../code/runs/m_c4/raw_r17.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4/raw_r18.txt.try0.txt](../code/runs/m_c4/raw_r18.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4/raw_r19.txt.try0.txt](../code/runs/m_c4/raw_r19.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4/raw_r20.txt.try0.txt](../code/runs/m_c4/raw_r20.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4/sealed_scores.json](../code/runs/m_c4/sealed_scores.json) | 历史密封卷的候选成绩和改动分类。 |
| [code/runs/m_c4/summary.json](../code/runs/m_c4/summary.json) | 该次运行的配置、最终策略、成功率与用量汇总。 |
| [code/runs/m_c4/trace.jsonl](../code/runs/m_c4/trace.jsonl) | 逐轮决定、逐题成败、候选源码及可用的用量数据。 |
| [code/runs/m_c4crash/prompt_r01.md](../code/runs/m_c4crash/prompt_r01.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4crash/prompt_r02.md](../code/runs/m_c4crash/prompt_r02.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4crash/prompt_r03.md](../code/runs/m_c4crash/prompt_r03.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4crash/prompt_r04.md](../code/runs/m_c4crash/prompt_r04.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4crash/prompt_r05.md](../code/runs/m_c4crash/prompt_r05.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4crash/prompt_r06.md](../code/runs/m_c4crash/prompt_r06.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4crash/prompt_r07.md](../code/runs/m_c4crash/prompt_r07.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4crash/prompt_r08.md](../code/runs/m_c4crash/prompt_r08.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4crash/prompt_r09.md](../code/runs/m_c4crash/prompt_r09.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4crash/prompt_r10.md](../code/runs/m_c4crash/prompt_r10.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4crash/prompt_r11.md](../code/runs/m_c4crash/prompt_r11.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4crash/prompt_r12.md](../code/runs/m_c4crash/prompt_r12.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4crash/prompt_r13.md](../code/runs/m_c4crash/prompt_r13.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4crash/prompt_r14.md](../code/runs/m_c4crash/prompt_r14.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4crash/prompt_r15.md](../code/runs/m_c4crash/prompt_r15.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4crash/prompt_r16.md](../code/runs/m_c4crash/prompt_r16.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4crash/prompt_r17.md](../code/runs/m_c4crash/prompt_r17.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4crash/prompt_r18.md](../code/runs/m_c4crash/prompt_r18.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4crash/prompt_r19.md](../code/runs/m_c4crash/prompt_r19.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4crash/prompt_r20.md](../code/runs/m_c4crash/prompt_r20.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/m_c4crash/raw_r01.txt.try0.txt](../code/runs/m_c4crash/raw_r01.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4crash/raw_r02.txt.try0.txt](../code/runs/m_c4crash/raw_r02.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4crash/raw_r03.txt.try0.txt](../code/runs/m_c4crash/raw_r03.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4crash/raw_r04.txt.try0.txt](../code/runs/m_c4crash/raw_r04.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4crash/raw_r05.txt.try0.txt](../code/runs/m_c4crash/raw_r05.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4crash/raw_r06.txt.try0.txt](../code/runs/m_c4crash/raw_r06.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4crash/raw_r07.txt.try0.txt](../code/runs/m_c4crash/raw_r07.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4crash/raw_r08.txt.try0.txt](../code/runs/m_c4crash/raw_r08.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4crash/raw_r09.txt.try0.txt](../code/runs/m_c4crash/raw_r09.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4crash/raw_r10.txt.try0.txt](../code/runs/m_c4crash/raw_r10.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4crash/raw_r11.txt.try0.txt](../code/runs/m_c4crash/raw_r11.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4crash/raw_r12.txt.try0.txt](../code/runs/m_c4crash/raw_r12.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4crash/raw_r13.txt.try0.txt](../code/runs/m_c4crash/raw_r13.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4crash/raw_r14.txt.try0.txt](../code/runs/m_c4crash/raw_r14.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4crash/raw_r15.txt.try0.txt](../code/runs/m_c4crash/raw_r15.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4crash/raw_r16.txt.try0.txt](../code/runs/m_c4crash/raw_r16.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4crash/raw_r17.txt.try0.txt](../code/runs/m_c4crash/raw_r17.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4crash/raw_r18.txt.try0.txt](../code/runs/m_c4crash/raw_r18.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4crash/raw_r19.txt.try0.txt](../code/runs/m_c4crash/raw_r19.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4crash/raw_r20.txt.try0.txt](../code/runs/m_c4crash/raw_r20.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/m_c4crash/sealed_scores.json](../code/runs/m_c4crash/sealed_scores.json) | 历史密封卷的候选成绩和改动分类。 |
| [code/runs/m_c4crash/summary.json](../code/runs/m_c4crash/summary.json) | 该次运行的配置、最终策略、成功率与用量汇总。 |
| [code/runs/m_c4crash/trace.jsonl](../code/runs/m_c4crash/trace.jsonl) | 逐轮决定、逐题成败、候选源码及可用的用量数据。 |
| [code/runs/v2_c3/prompt_r01.md](../code/runs/v2_c3/prompt_r01.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c3/prompt_r02.md](../code/runs/v2_c3/prompt_r02.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c3/prompt_r03.md](../code/runs/v2_c3/prompt_r03.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c3/prompt_r04.md](../code/runs/v2_c3/prompt_r04.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c3/prompt_r05.md](../code/runs/v2_c3/prompt_r05.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c3/prompt_r06.md](../code/runs/v2_c3/prompt_r06.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c3/prompt_r07.md](../code/runs/v2_c3/prompt_r07.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c3/prompt_r08.md](../code/runs/v2_c3/prompt_r08.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c3/prompt_r09.md](../code/runs/v2_c3/prompt_r09.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c3/prompt_r10.md](../code/runs/v2_c3/prompt_r10.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c3/prompt_r11.md](../code/runs/v2_c3/prompt_r11.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c3/prompt_r12.md](../code/runs/v2_c3/prompt_r12.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c3/prompt_r13.md](../code/runs/v2_c3/prompt_r13.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c3/prompt_r14.md](../code/runs/v2_c3/prompt_r14.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c3/prompt_r15.md](../code/runs/v2_c3/prompt_r15.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c3/prompt_r16.md](../code/runs/v2_c3/prompt_r16.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c3/prompt_r17.md](../code/runs/v2_c3/prompt_r17.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c3/prompt_r18.md](../code/runs/v2_c3/prompt_r18.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c3/prompt_r19.md](../code/runs/v2_c3/prompt_r19.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c3/prompt_r20.md](../code/runs/v2_c3/prompt_r20.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c3/raw_r01.txt.try0.txt](../code/runs/v2_c3/raw_r01.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c3/raw_r02.txt.try0.txt](../code/runs/v2_c3/raw_r02.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c3/raw_r03.txt.try0.txt](../code/runs/v2_c3/raw_r03.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c3/raw_r04.txt.try0.txt](../code/runs/v2_c3/raw_r04.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c3/raw_r05.txt.try0.txt](../code/runs/v2_c3/raw_r05.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c3/raw_r06.txt.try0.txt](../code/runs/v2_c3/raw_r06.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c3/raw_r07.txt.try0.txt](../code/runs/v2_c3/raw_r07.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c3/raw_r08.txt.try0.txt](../code/runs/v2_c3/raw_r08.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c3/raw_r09.txt.try0.txt](../code/runs/v2_c3/raw_r09.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c3/raw_r10.txt.try0.txt](../code/runs/v2_c3/raw_r10.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c3/raw_r11.txt.try0.txt](../code/runs/v2_c3/raw_r11.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c3/raw_r12.txt.try0.txt](../code/runs/v2_c3/raw_r12.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c3/raw_r13.txt.try0.txt](../code/runs/v2_c3/raw_r13.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c3/raw_r14.txt.try0.txt](../code/runs/v2_c3/raw_r14.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c3/raw_r15.txt.try0.txt](../code/runs/v2_c3/raw_r15.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c3/raw_r16.txt.try0.txt](../code/runs/v2_c3/raw_r16.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c3/raw_r17.txt.try0.txt](../code/runs/v2_c3/raw_r17.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c3/raw_r18.txt.try0.txt](../code/runs/v2_c3/raw_r18.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c3/raw_r19.txt.try0.txt](../code/runs/v2_c3/raw_r19.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c3/raw_r20.txt.try0.txt](../code/runs/v2_c3/raw_r20.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c3/sealed_scores.json](../code/runs/v2_c3/sealed_scores.json) | 历史密封卷的候选成绩和改动分类。 |
| [code/runs/v2_c3/summary.json](../code/runs/v2_c3/summary.json) | 该次运行的配置、最终策略、成功率与用量汇总。 |
| [code/runs/v2_c3/trace.jsonl](../code/runs/v2_c3/trace.jsonl) | 逐轮决定、逐题成败、候选源码及可用的用量数据。 |
| [code/runs/v2_c4/prompt_r01.md](../code/runs/v2_c4/prompt_r01.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4/prompt_r02.md](../code/runs/v2_c4/prompt_r02.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4/prompt_r03.md](../code/runs/v2_c4/prompt_r03.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4/prompt_r04.md](../code/runs/v2_c4/prompt_r04.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4/prompt_r05.md](../code/runs/v2_c4/prompt_r05.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4/prompt_r06.md](../code/runs/v2_c4/prompt_r06.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4/prompt_r07.md](../code/runs/v2_c4/prompt_r07.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4/prompt_r08.md](../code/runs/v2_c4/prompt_r08.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4/prompt_r09.md](../code/runs/v2_c4/prompt_r09.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4/prompt_r10.md](../code/runs/v2_c4/prompt_r10.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4/prompt_r11.md](../code/runs/v2_c4/prompt_r11.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4/prompt_r12.md](../code/runs/v2_c4/prompt_r12.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4/prompt_r13.md](../code/runs/v2_c4/prompt_r13.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4/prompt_r14.md](../code/runs/v2_c4/prompt_r14.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4/prompt_r15.md](../code/runs/v2_c4/prompt_r15.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4/prompt_r16.md](../code/runs/v2_c4/prompt_r16.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4/prompt_r17.md](../code/runs/v2_c4/prompt_r17.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4/prompt_r18.md](../code/runs/v2_c4/prompt_r18.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4/prompt_r19.md](../code/runs/v2_c4/prompt_r19.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4/prompt_r20.md](../code/runs/v2_c4/prompt_r20.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4/raw_r01.txt.try0.txt](../code/runs/v2_c4/raw_r01.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4/raw_r02.txt.try0.txt](../code/runs/v2_c4/raw_r02.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4/raw_r03.txt.try0.txt](../code/runs/v2_c4/raw_r03.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4/raw_r04.txt.try0.txt](../code/runs/v2_c4/raw_r04.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4/raw_r05.txt.try0.txt](../code/runs/v2_c4/raw_r05.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4/raw_r06.txt.try0.txt](../code/runs/v2_c4/raw_r06.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4/raw_r07.txt.try0.txt](../code/runs/v2_c4/raw_r07.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4/raw_r08.txt.try0.txt](../code/runs/v2_c4/raw_r08.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4/raw_r09.txt.try0.txt](../code/runs/v2_c4/raw_r09.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4/raw_r10.txt.try0.txt](../code/runs/v2_c4/raw_r10.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4/raw_r11.txt.try0.txt](../code/runs/v2_c4/raw_r11.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4/raw_r12.txt.try0.txt](../code/runs/v2_c4/raw_r12.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4/raw_r13.txt.try0.txt](../code/runs/v2_c4/raw_r13.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4/raw_r14.txt.try0.txt](../code/runs/v2_c4/raw_r14.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4/raw_r15.txt.try0.txt](../code/runs/v2_c4/raw_r15.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4/raw_r16.txt.try0.txt](../code/runs/v2_c4/raw_r16.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4/raw_r17.txt.try0.txt](../code/runs/v2_c4/raw_r17.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4/raw_r18.txt.try0.txt](../code/runs/v2_c4/raw_r18.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4/raw_r19.txt.try0.txt](../code/runs/v2_c4/raw_r19.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4/raw_r20.txt.try0.txt](../code/runs/v2_c4/raw_r20.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4/replay.json](../code/runs/v2_c4/replay.json) | 基于存档轨迹的门控重放输出。 |
| [code/runs/v2_c4/sealed_scores.json](../code/runs/v2_c4/sealed_scores.json) | 历史密封卷的候选成绩和改动分类。 |
| [code/runs/v2_c4/summary.json](../code/runs/v2_c4/summary.json) | 该次运行的配置、最终策略、成功率与用量汇总。 |
| [code/runs/v2_c4/trace.jsonl](../code/runs/v2_c4/trace.jsonl) | 逐轮决定、逐题成败、候选源码及可用的用量数据。 |
| [code/runs/v2_c4crash/prompt_r01.md](../code/runs/v2_c4crash/prompt_r01.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4crash/prompt_r02.md](../code/runs/v2_c4crash/prompt_r02.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4crash/prompt_r03.md](../code/runs/v2_c4crash/prompt_r03.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4crash/prompt_r04.md](../code/runs/v2_c4crash/prompt_r04.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4crash/prompt_r05.md](../code/runs/v2_c4crash/prompt_r05.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4crash/prompt_r06.md](../code/runs/v2_c4crash/prompt_r06.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4crash/prompt_r07.md](../code/runs/v2_c4crash/prompt_r07.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4crash/prompt_r08.md](../code/runs/v2_c4crash/prompt_r08.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4crash/prompt_r09.md](../code/runs/v2_c4crash/prompt_r09.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4crash/prompt_r10.md](../code/runs/v2_c4crash/prompt_r10.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4crash/prompt_r11.md](../code/runs/v2_c4crash/prompt_r11.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4crash/prompt_r12.md](../code/runs/v2_c4crash/prompt_r12.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4crash/prompt_r13.md](../code/runs/v2_c4crash/prompt_r13.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4crash/prompt_r14.md](../code/runs/v2_c4crash/prompt_r14.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4crash/prompt_r15.md](../code/runs/v2_c4crash/prompt_r15.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4crash/prompt_r16.md](../code/runs/v2_c4crash/prompt_r16.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4crash/prompt_r17.md](../code/runs/v2_c4crash/prompt_r17.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4crash/prompt_r18.md](../code/runs/v2_c4crash/prompt_r18.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4crash/prompt_r19.md](../code/runs/v2_c4crash/prompt_r19.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4crash/prompt_r20.md](../code/runs/v2_c4crash/prompt_r20.md) | 该轮提交给模型的完整提示词。 |
| [code/runs/v2_c4crash/raw_r01.txt.try0.txt](../code/runs/v2_c4crash/raw_r01.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4crash/raw_r02.txt.try0.txt](../code/runs/v2_c4crash/raw_r02.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4crash/raw_r03.txt.try0.txt](../code/runs/v2_c4crash/raw_r03.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4crash/raw_r04.txt.try0.txt](../code/runs/v2_c4crash/raw_r04.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4crash/raw_r05.txt.try0.txt](../code/runs/v2_c4crash/raw_r05.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4crash/raw_r06.txt.try0.txt](../code/runs/v2_c4crash/raw_r06.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4crash/raw_r07.txt.try0.txt](../code/runs/v2_c4crash/raw_r07.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4crash/raw_r08.txt.try0.txt](../code/runs/v2_c4crash/raw_r08.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4crash/raw_r09.txt.try0.txt](../code/runs/v2_c4crash/raw_r09.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4crash/raw_r10.txt.try0.txt](../code/runs/v2_c4crash/raw_r10.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4crash/raw_r11.txt.try0.txt](../code/runs/v2_c4crash/raw_r11.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4crash/raw_r12.txt.try0.txt](../code/runs/v2_c4crash/raw_r12.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4crash/raw_r13.txt.try0.txt](../code/runs/v2_c4crash/raw_r13.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4crash/raw_r14.txt.try0.txt](../code/runs/v2_c4crash/raw_r14.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4crash/raw_r15.txt.try0.txt](../code/runs/v2_c4crash/raw_r15.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4crash/raw_r16.txt.try0.txt](../code/runs/v2_c4crash/raw_r16.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4crash/raw_r17.txt.try0.txt](../code/runs/v2_c4crash/raw_r17.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4crash/raw_r18.txt.try0.txt](../code/runs/v2_c4crash/raw_r18.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4crash/raw_r19.txt.try0.txt](../code/runs/v2_c4crash/raw_r19.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4crash/raw_r20.txt.try0.txt](../code/runs/v2_c4crash/raw_r20.txt.try0.txt) | 该轮模型原始回复，供核对生成内容和失效原因。 |
| [code/runs/v2_c4crash/sealed_scores.json](../code/runs/v2_c4crash/sealed_scores.json) | 历史密封卷的候选成绩和改动分类。 |
| [code/runs/v2_c4crash/summary.json](../code/runs/v2_c4crash/summary.json) | 该次运行的配置、最终策略、成功率与用量汇总。 |
| [code/runs/v2_c4crash/trace.jsonl](../code/runs/v2_c4crash/trace.jsonl) | 逐轮决定、逐题成败、候选源码及可用的用量数据。 |

</details>

<details>

<summary>代码、配置与项目入口（56 项）</summary>

| 文件 | 作用 |
| --- | --- |
| [.gitignore](../.gitignore) | 排除本机凭据、实验私有区、虚拟环境和缓存。 |
| [README.md](../README.md) | 项目主页，概览研究问题、主结果与复现命令。 |
| [START_HERE.md](../START_HERE.md) | 原复现包的分级使用指南，包含离线检查、仿真复评与闭环运行。 |
| [code/accept.py](../code/accept.py) | 实现各条件的补丁采纳规则与精确配对门控。 |
| [code/attribute.py](../code/attribute.py) | 把仿真故障按抓取、滑落和放置等原因归类。 |
| [code/bench/m01_lowpass.py](../code/bench/m01_lowpass.py) | 供离线冒烟替代模型调用的固定策略候选。 |
| [code/bench/m02_slow.py](../code/bench/m02_slow.py) | 供离线冒烟替代模型调用的固定策略候选。 |
| [code/bench/m03_fast.py](../code/bench/m03_fast.py) | 供离线冒烟替代模型调用的固定策略候选。 |
| [code/bench/m04_drop_ahead.py](../code/bench/m04_drop_ahead.py) | 供离线冒烟替代模型调用的固定策略候选。 |
| [code/bench/m05_deadband.py](../code/bench/m05_deadband.py) | 供离线冒烟替代模型调用的固定策略候选。 |
| [code/bench/m06_damp_z.py](../code/bench/m06_damp_z.py) | 供离线冒烟替代模型调用的固定策略候选。 |
| [code/bench/m07_grip_lock.py](../code/bench/m07_grip_lock.py) | 供离线冒烟替代模型调用的固定策略候选。 |
| [code/bench/order.json](../code/bench/order.json) | 离线冒烟时的固定候选顺序。 |
| [code/build_docx.py](../code/build_docx.py) | 生成历史课程提案的 Word 版式。 |
| [code/config.py](../code/config.py) | 集中管理任务、噪声、模型、路径和预算参数。 |
| [code/evalx.py](../code/evalx.py) | 执行逐场景仿真并输出成败与失败轨迹。 |
| [code/experiment_v3.py](../code/experiment_v3.py) | 冻结密封凭证、锁定最终策略并一次性批量评分。 |
| [code/final_eval.py](../code/final_eval.py) | 历史实验的密封评分和逐轮分类入口。 |
| [code/highlights.py](../code/highlights.py) | 按逐轮成败翻转选择可录像的场景。 |
| [code/loop.py](../code/loop.py) | 驱动独立采样与 C4 迭代，以及余额中断后的恢复。 |
| [code/libero_compare.py](../code/libero_compare.py) | 运行 LIBERO 开发集、生成失败摘要及配对比较导出结果。 |
| [code/make_media.sh](../code/make_media.sh) | 批量生成历史对比录像。 |
| [code/make_policy.py](../code/make_policy.py) | 解析、校验、装载候选源码并运行仿真冒烟。 |
| [code/plot.py](../code/plot.py) | 从历史轨迹生成 v2 结果图。 |
| [code/plot_v3.py](../code/plot_v3.py) | 将正式 v3 终局分数排成增益图。 |
| [code/policy_worker.py](../code/policy_worker.py) | 在 macOS 隔离进程中执行模型生成策略。 |
| [code/propose.py](../code/propose.py) | 构造提示词，连接模型接口或使用离线测试候选。 |
| [code/record.py](../code/record.py) | 用同一仿真种子渲染新旧策略并核对成败。 |
| [code/replay.py](../code/replay.py) | 离线重放历史门控统计与效力分析。 |
| [code/report.py](../code/report.py) | 从历史轨迹汇总逐轮结果表。 |
| [code/report_v3.py](../code/report_v3.py) | 核验正式轨迹、门控与最终策略哈希，重建正式结果表。 |
| [code/resplit.py](../code/resplit.py) | 按参照策略的成功分布生成和审计历史切分。 |
| [code/rsi_lab/EXPERIMENT_REPORT.md](../code/rsi_lab/EXPERIMENT_REPORT.md) | 早期机器人仿真基线实验报告。 |
| [code/rsi_lab/aggregate.py](../code/rsi_lab/aggregate.py) | 汇总早期机器人实验结果。 |
| [code/rsi_lab/attribution.py](../code/rsi_lab/attribution.py) | 早期机器人轨迹的失败归因实现。 |
| [code/rsi_lab/cap_policies.py](../code/rsi_lab/cap_policies.py) | CaPV0 等参照控制器和候选继承用的基类。 |
| [code/rsi_lab/collect_demos.py](../code/rsi_lab/collect_demos.py) | 采集早期控制器演示数据。 |
| [code/rsi_lab/common.py](../code/rsi_lab/common.py) | 封装 Fetch 环境、观测、成功率和持物检测。 |
| [code/rsi_lab/debug_frames.py](../code/rsi_lab/debug_frames.py) | 定位早期仿真逐帧行为的调试工具。 |
| [code/rsi_lab/probe_noise.py](../code/rsi_lab/probe_noise.py) | 检查早期不同噪声设置的影响。 |
| [code/rsi_lab/run_arms.py](../code/rsi_lab/run_arms.py) | 运行早期多对照组实验。 |
| [code/rsi_lab/sanity.py](../code/rsi_lab/sanity.py) | 核查基础仿真和环境设置。 |
| [code/rsi_lab/train_bc.py](../code/rsi_lab/train_bc.py) | 早期行为克隆参照实现。 |
| [code/rsi_lab/train_dagger.py](../code/rsi_lab/train_dagger.py) | 早期 DAgger 参照实现。 |
| [code/rsi_lab/train_sac.py](../code/rsi_lab/train_sac.py) | 早期 SAC 参照实现。 |
| [code/run_all.sh](../code/run_all.sh) | 串起历史闭环、评分、图表和报告流程。 |
| [code/run_v3.sh](../code/run_v3.sh) | 启动四条 Flash 正式运行或同模型续跑并锁定最终策略。 |
| [code/sealed.py](../code/sealed.py) | 管理历史密封集、访问日志和练习集评测。 |
| [code/sealed_reads.log](../code/sealed_reads.log) | 历史考卷开启记录，含作废集和正式 v2 的审计证据。 |
| [code/split.json](../code/split.json) | 历史冻结切分，包含 v3 复用的练习卷 A。 |
| [code/split_scan.json](../code/split_scan.json) | 历史分层切分的参照策略逐种子结果。 |
| [code/stats.py](../code/stats.py) | 实现精确 McNemar、配对计数和区间计算。 |
| [code/tests/test_protocol.py](../code/tests/test_protocol.py) | 检查仿真执行器与原评测协议的一致性。 |
| [code/tests/test_libero_compare.py](../code/tests/test_libero_compare.py) | 检查 LIBERO 回合配对、测试集边界、反馈和控制设置。 |
| [code/tests/test_search.py](../code/tests/test_search.py) | 检查独立和迭代模式的预算、选版和反馈逻辑。 |
| [reeval.py](../reeval.py) | 在练习集上重新运行指定策略并报告成功率。 |
| [requirements.txt](../requirements.txt) | 固定仿真和模型接口所需的 Python 依赖。 |
| [verify.py](../verify.py) | 离线核对历史 v2 结果、密封切分哈希和逐轮门控决定。 |

</details>
