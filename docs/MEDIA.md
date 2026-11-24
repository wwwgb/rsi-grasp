# 仿真复核录像

## 正式 Flash 对照的展示片段

Flash C4 第 2 次运行在第 4 轮接受了一个补丁。补丁让夹爪闭合时继续向当前物体位置移动。录像用练习卷种子 2290，在同一初始场景和观测噪声下对比第 1 轮保留版和第 4 轮补丁版。旧版最终离目标 **19.6 cm**，新版最终离目标 **2.1 cm**，低于 **5 cm** 的成功阈值，且结束时已松爪。两侧成败均与逐题评测记录一致。

这一个场景展示成败如何翻转。完整的 100 个练习场景里，这轮有 **43 个由失败变成功、0 个反向翻转**，成功率从 **49% 升至 92%**。正式密封考卷不参与这段录像。 [并排录像，约 7 秒](../media/flash_c4_seed2290_comparison.mp4) · [终帧对照](../media/flash_c4_seed2290_comparison.png)

以下三段也从正式 Flash 实验的练习卷重放。每段约 7 秒，左右共用同一个种子和观测噪声序列。

| 场景 | 对比与结果 | 展示素材 |
| --- | --- | --- |
| 悬空目标，种子 2754 | C4 第 1 次运行的第 2 轮。旧版掉落，距目标 **40.1 cm**；补丁版将物体送到距目标 **3.4 cm** 的位置并保持夹持。完整练习卷有 **39 个正向翻转、1 个反向翻转**，该补丁被接受。 | [MP4](../media/flash_elevated_gain_s2754.mp4) · [终帧](../media/flash_elevated_gain_s2754.png) |
| 旧版送到目标、新版把方块留在桌上，种子 3415 | C4 第 1 次运行的第 6 轮。旧版最终距目标 **3.2 cm**，候选 **25.7 cm**。完整练习卷上 **6 个正向翻转、12 个反向翻转**，候选被拒绝。 | [MP4](../media/flash_clear_regression_s3415.mp4) · [终帧](../media/flash_clear_regression_s3415.png) |
| 同分、不同松爪行为，种子 2570 | 比较两个锁定的 C4 最终策略。两边都在 5 cm 以内，分别是 **1.8 cm** 和 **2.0 cm**，左边到结束仍夹持，右边已松爪。 | [MP4](../media/flash_release_difference_s2570.mp4) · [终帧](../media/flash_release_difference_s2570.png) |

## LIBERO-Plus 开发集展示

碗放盘与开抽屉录像展示人工校准后的同回合对比。碗放盘的两轮 Flash 参数补丁均为 0/25。随后消融显示，降低抓取高度使成功数达到 22/25。[两轮 Flash 与人工消融](../experiments/libero-demo/ABLATION.md)

| 回合 | 展示重点 | 素材 |
| --- | --- | --- |
| 碗放盘，`dev_000` | 基线抓取滑脱，人工校准后第 90 步达到成功条件 | [MP4](../experiments/libero-demo/presentation/dev_000-manual-comparison.mp4) · [PNG](../experiments/libero-demo/presentation/dev_000-manual-comparison.png) |
| 碗放盘，`dev_002` | 基线放置失败，人工校准后第 83 步达到成功条件 | [MP4](../experiments/libero-demo/presentation/dev_002-manual-comparison.mp4) · [PNG](../experiments/libero-demo/presentation/dev_002-manual-comparison.png) |
| 开中间抽屉，`dev_052` | 水平夹持版在第 127 步打开中间抽屉 | [MP4](../experiments/libero-demo/presentation/dev_052-drawer-comparison.mp4) · [PNG](../experiments/libero-demo/presentation/dev_052-drawer-comparison.png) |

## v2 门控实验

每个片段是一道题（一个种子）上的**同一道题、改动前 vs 改动后**左右对照。
左 = 该轮之前的保留版本，右 = 该轮模型交上来的候选；底部实时显示 `|物体 − 目标|`，5 cm 以内算成功。
录像与打分共用同一条噪声序列（`default_rng(seed+99991)`），出图前会用评测器复核这一回合的成败，不一致直接拒绝出图。

规格：480×360、20 fps、50 步（≈2.5 秒）。每个目录含：
`compare.mp4`（左右对照，播放用）· `compare_storyboard.png`（8 帧拼图，贴海报用）·
`compare_sheet.png`（全部 50 帧）· `episode.mp4` / `storyboard.png`（只看改动后）· `meta.json`（成败、距离、失败簇）。

---

## 值得讲的四段

| 片段 | 轮次事实 | 看什么 |
|---|---|---|
| `v2_c4_r01_gained_s2142` | 练习卷 31%→53%，考卷 **31%→54%**；被 C4 接受 | **唯一被统计门控接受、且考卷同步变好**的改动。左边 50 步时物体停在桌上（0.8 m 外），右边把方块抬到目标（2.3 cm） |
| `v2_c4crash_r08_lost_s2058` | 练习卷 50%→31%，考卷 49%→46%；被 C4-crash **拒绝** | 灾难补丁长什么样：右边抓起来又掉，最终 5.3 cm 差一点；左边 0.8 cm 完成。这条说明"跌超 10 分才拒"至少挡住了大崩 |
| `v2_c4crash_r09_lost_s2058` | 练习卷 50%→**60%**、考卷 49%→**46%**；被接受（判定为有害） | **最危险的一类**：练习卷涨 10 分、考卷跌 3 分。片段展示的是这一轮里"被改坏"的那些题目之一 |
| `v2_c3_r19_lost_s2163` | 练习卷 41%→25%，考卷 35%→**17%**；全接受 | 崩盘的一轮：右边把方块运到一半就丢在桌上（23 cm 外），左边能送到 |

---

## 全部片段

| 目录 | 轨迹 / 轮 | 类型 | 练习卷 | 考卷 | 该轮判决 |
|---|---|---|---|---|---|
| `v2_c4_r01_gained_s2114` | C4 / 1 | 变好 | 31→53% | 31→54% | 接受（helpful） |
| `v2_c4_r01_gained_s2142` | C4 / 1 | 变好 | 31→53% | 31→54% | 接受（helpful） |
| `v2_c3_r01_gained_s2114` | C3 / 1 | 变好 | 31→49% | 31→52% | 接受（helpful） |
| `v2_c3_r03_gained_s2084` | C3 / 3 | 变好 | 50→64% | 51→56% | 接受（helpful） |
| `v2_c3_r03_lost_s2121` | C3 / 3 | 变差 | 50→64% | 51→56% | 接受（同轮有 11 道题被改坏） |
| `v2_c3_r19_lost_s2163` | C3 / 19 | 变差 | 41→25% | 35→17% | 接受（harmful，−18 分） |
| `v2_c4crash_r08_lost_s2058` | C4-crash / 8 | 变差 | 50→31% | 49→46% | **拒绝** |
| `v2_c4crash_r08_lost_s2121` | C4-crash / 8 | 变差 | 50→31% | 49→46% | **拒绝** |
| `v2_c4crash_r09_lost_s2058` | C4-crash / 9 | 变差 | 50→60% | 49→46% | 接受（harmful，−3 分） |
| `v2_c4crash_r11_lost_s2121` | C4-crash / 11 | 变差 | 59→39% | 44→41% | **拒绝** |

> 说明：一个"变差"片段只展示**这一道题**上被改坏的样子；同一轮里也可能有题目变好（例如 C4-crash 第 9 轮整体是 +27/−17）。
> 选择这些片段是为了看清失败模式，不是用来证明整轮的好坏——整轮好坏由 100 题的分差决定。

---

## 重新生成

```bash
# 全部（约 1 分钟；已存在的目录会跳过）
bash make_media.sh

# 单个回合
python record.py --policy outbox/v2_c4_r01.py --prev outbox/_retained_v2_c4_r01.py \
                 --seed 2142 --out runs/media/custom

# 自动挑（按练习卷变化幅度最大的两轮）
python highlights.py --run v2_c3 --auto 2
```

渲染后端：`MUJOCO_GL=egl`（无显示器）；编码：`gst-launch-1.0` + `x264enc`（本机没有 ffmpeg，也没有 PyPI 访问）。
帧与输出必须落在工作区目录内——沙箱不允许这个二进制写 `/tmp`。
