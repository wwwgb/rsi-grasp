# 碗放盘参数消融

这组实验拆开了展示录像中同时应用的两个参数改动，用来区分降低抓取高度和增加碗沿偏移各自的作用。

## 实验设置

复用 Flash 第二轮的控制器和 25 个锁定 `spatial_t0` 开发回合。四组均沿世界 Y 轴调整碗沿偏移，使用同一 RGB-D 碗心估计、控制模式和成功条件。新增三组在同一台 AutoDL RTX 5090 上并行运行。每组用 220 步内的官方成功判定作为主指标，也记录 450 步内的成功。

| 组别 | 抓取高度 `grip_height` | 碗沿偏移 `rim_offset` |
| --- | ---: | ---: |
| [Flash 第二轮基准](runs/spatial-flash02/episodes.jsonl) | 0.958 m | 0.040 m |
| 只降低高度 | 0.942 m | 0.040 m |
| 只增加偏移 | 0.958 m | 0.050 m |
| 两项都改 | 0.942 m | 0.050 m |

现有控制器把同一个 `rim_offset` 用在抓取和放置路点。偏移组测量的是该参数在整段控制中的效果，回合结果无法单独区分抓取和放置阶段各自的贡献。

## 实验结果

| 组别 | 220 步内成功 | 450 步内成功 | 相对基准：失败转成功 / 成功转失败 | 剩余失败 |
| --- | ---: | ---: | ---: | --- |
| Flash 第二轮基准 | 0/25 | 0/25 | — | 24 次抓取滑脱、1 次接近失败 |
| [只降低高度](ablation/low-height/episodes.jsonl) | **22/25（88%）** | 22/25 | 22 / 0 | 1 次抓取滑脱、2 次放置失败 |
| [只增加偏移](ablation/large-offset/episodes.jsonl) | 0/25 | 0/25 | 0 / 0 | 23 次抓取滑脱、1 次接近失败、1 次放置失败 |
| [两项都改](ablation/both/episodes.jsonl) | **22/25（88%）** | 22/25 | 22 / 0 | 3 次抓取滑脱 |

**降低抓取高度解释了这批回合上的成功率提升。** 在两种偏移设置下，抓取高度降低 16 毫米都使成功率增加 88 个百分点。抓取高度固定时，增加 10 毫米的偏移带来的净变化均为 0 个百分点。

偏移仍改变了个别回合。在较低的抓取高度下，从 40 毫米增到 50 毫米后，`dev_006`、`dev_024` 由失败转为成功，`dev_017`、`dev_021` 由成功转为失败。两个低高度版本共有 20 个成功回合，`dev_013` 在四组均失败。

这是锁定的单任务开发集上的描述性结果。两项参数源自先前的人工校准，报告时应归为人工消融。留出集和域外测试需要单独验证。[配对分析与回合 ID](ablation/analysis.json)

## 复现

先按 [LIBERO 启动与实验协议](../../docs/LIBERO_EXTENSION.md) 配置真实仿真。在项目根目录设置启动环境。将 `BENCHMARK` 指向同一固定版本的评测仓库。

```bash
export PYTHONPATH="$PWD/experiments/libero-demo:${PYTHONPATH:-}"
export MUJOCO_GL=egl
python3 code/libero_compare.py --benchmark "$BENCHMARK" run-dev --backend libero \
  --tasks spatial_t0 --policy-class demo_policy:SpatialPolicy \
  --policy-kwargs '{"label":"ablation-low-height","horizontal_axis":1,"center_mode":1,"grip_height":0.942,"rim_offset":0.040}' \
  --out runs/ablation-low-height
python3 code/libero_compare.py --benchmark "$BENCHMARK" run-dev --backend libero \
  --tasks spatial_t0 --policy-class demo_policy:SpatialPolicy \
  --policy-kwargs '{"label":"ablation-large-offset","horizontal_axis":1,"center_mode":1,"grip_height":0.958,"rim_offset":0.050}' \
  --out runs/ablation-large-offset
python3 code/libero_compare.py --benchmark "$BENCHMARK" run-dev --backend libero \
  --tasks spatial_t0 --policy-class demo_policy:SpatialPolicy \
  --policy-kwargs '{"label":"ablation-both","horizontal_axis":1,"center_mode":1,"grip_height":0.942,"rim_offset":0.050}' \
  --out runs/ablation-both
```
