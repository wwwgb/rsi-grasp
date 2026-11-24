# LIBERO-Plus RSI 展示实验

本轮在 AutoDL 的 NVIDIA RTX 5090 上使用 EGL 渲染，主任务为 LIBERO-Plus 的 `spatial_t0`（把位于盘子和小烤碗之间的黑碗放到盘子上）。主实验在同一批 25 个锁定开发回合比较初始控制器和两个 Flash 建议的累积补丁。抽屉任务 `goal_t0` 只用于小样本补充展示。

## 实验设置

- 固定 [LIBERO-RSI Bench `b452ab3`](https://github.com/haoxixi1/libero-rsi-bench/tree/b452ab36fb758ddd4f8374e563e69dbdafe6c83c) 和 [LIBERO-Plus `4976dc3`](https://github.com/sylvestf/LIBERO-plus/tree/4976dc30028e805ff8094b55501d532c48fec182)，评测使用 MuJoCo 2.3.7 和 robosuite 1.4.1。保留原始官方场景，只从正式资源包提取本次两个任务所需文件。
- 所有碗放盘策略使用腕部与外部相机的标准 RGB-D 观测接口及 `osc_delta_eef`。碗心来自外部相机的深度和颜色，盘子位置采用该干净场景的固定先验。开发时用仿真坐标核对深度估计和失败位姿，评测时策略只使用标准观测接口。
- Flash 第一次根据开发集三回合的滑脱和放置错误，选择把碗沿偏移从世界 X 轴换到夹爪沿其闭合的 Y 轴。第二次根据相同回合的失败和位姿反馈，选择启用已实现的 RGB-D 碗沿圆拟合，保留第一次的方向改动。两个版本代表固定顺序的累积诊断，分别与基线配对。单任务开发集用于描述性对照。
- 人工校准在第二版基础上将抓取参考高度从 `0.958` 降到 `0.942` 米，碗沿偏移从 `0.040` 增到 `0.050` 米。只在相同三个开发回合复演，单独用于说明动作差异。

## 25 回合结果

| 版本 | 标准预算（220 步） | 延长预算（450 步） | 主要失败 |
| --- | ---: | ---: | --- |
| [初始控制器](runs/spatial-base/summary.json) | 0/25 | 0/25 | 抓取滑脱 24 次、放置失败 1 次 |
| [Flash 第一轮](runs/spatial-flash/summary.json) | 0/25 | 0/25 | 抓取滑脱 22 次、放置失败 2 次、接近失败 1 次 |
| [Flash 第二轮](runs/spatial-flash02/summary.json) | 0/25 | 0/25 | 抓取滑脱 24 次、接近失败 1 次 |

两轮 Flash 补丁相对基线都没有改变任何一题的成败。两次提议合计 1,210 个输入与输出 token。实验范围为单任务开发集，结论是这两种参数改动在该设置下未改善成功率。完整 C4 门控和域外迁移评测超出本次展示范围。逐回合数据见各版本的 `episodes.jsonl`。[第一轮配对记录](comparison-flash01.json) · [第二轮配对记录](comparison-flash02.json)

后续把人工校准拆开在同一批 25 回合上评测。只降低抓取高度和两项都改均为 **22/25**，只增加偏移为 **0/25**。[参数消融、成败翻转及复现命令](ABLATION.md)

## 答辩录像

| 回合 | 对比 | 录像与关键帧 |
| --- | --- | --- |
| `dev_000` | 基线抓取滑脱，人工校准版在第 90 步达到成功条件 | [MP4](presentation/dev_000-manual-comparison.mp4) · [PNG](presentation/dev_000-manual-comparison.png) |
| `dev_002` | 基线放置失败，人工校准版在第 83 步达到成功条件 | [MP4](presentation/dev_002-manual-comparison.mp4) · [PNG](presentation/dev_002-manual-comparison.png) |
| `dev_052` | 垂直接近失败，人工校准的水平夹持版在第 127 步拉开中间抽屉 | [MP4](presentation/dev_052-drawer-comparison.mp4) · [PNG](presentation/dev_052-drawer-comparison.png) |

碗放盘人工对照在初始三个回合由 **0/3 到 3/3**。抽屉在相同三个回合由 **0/3 到 3/3**。水平版将腕部绕世界 X 轴旋转 `-90°`，使用更远的接近位置和按把手中心调整的抓取高度。录像使用官方成功条件触发时的画面。

## 复现

在已安装 LIBERO-Plus 和资源的 Bash 终端，从 RSI Grasp 根目录运行。将 `BENCHMARK` 指向固定版本的外部评测仓库。三个输出目录需要事先不存在。

```bash
export PYTHONPATH="$PWD/experiments/libero-demo:${PYTHONPATH:-}"
export MUJOCO_GL=egl
python3 code/libero_compare.py --benchmark "$BENCHMARK" run-dev --backend libero \
  --tasks spatial_t0 --policy-class demo_policy:SpatialPolicy --out runs/spatial-base
python3 code/libero_compare.py --benchmark "$BENCHMARK" run-dev --backend libero \
  --tasks spatial_t0 --policy-class demo_policy:SpatialPolicy \
  --policy-kwargs '{"label":"flash01","horizontal_axis":1}' --out runs/spatial-flash
python3 code/libero_compare.py --benchmark "$BENCHMARK" run-dev --backend libero \
  --tasks spatial_t0 --policy-class demo_policy:SpatialPolicy \
  --policy-kwargs '{"label":"flash02","horizontal_axis":1,"center_mode":1}' --out runs/spatial-flash02
python3 code/libero_compare.py --benchmark "$BENCHMARK" compare \
  --incumbent runs/spatial-base --candidate runs/spatial-flash02
```

模型记录保留了[第一轮输入](spatial-prompt-01.txt)、[第一轮回复](spatial-patch-01.json)、[第二轮输入](spatial-prompt-02.txt)及[第二轮回复](spatial-patch-02.json)。用 [定点复演入口](replay_case.py) 可按开发集 ID 单独复演。下列参数复现两条人工校准策略。

| 策略类 | `--policy-kwargs` |
| --- | --- |
| `demo_policy:SpatialPolicy` | `{"label":"manual-calibration","horizontal_axis":1,"center_mode":1,"grip_height":0.942,"rim_offset":0.050}` |
| `demo_policy:DrawerPolicy` | `{"label":"horizontal","approach_clearance":0.115,"handle_y":-0.133,"handle_z":1.015,"tilt_degrees":-90}` |
