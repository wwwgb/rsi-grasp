# LIBERO 多任务扩展

原项目在 FetchPickAndPlace 上研究冻结语言模型能否根据失败反馈修改策略，以及 C4 配对门控能否筛出有效改动。这个扩展把同一评测设计搬到四个语言条件任务，并让冻结策略接受域内和域外评测。仿真、扰动和成功判定沿用 [LIBERO-RSI Bench 固定版本](https://github.com/haoxixi1/libero-rsi-bench/tree/b452ab36fb758ddd4f8374e563e69dbdafe6c83c)。

| 任务 | 目标 |
| --- | --- |
| `spatial_t0` | 把盘子与小烤碗之间的碗放到盘子上 |
| `object_t0` | 把字母汤罐放进篮子 |
| `goal_t0` | 拉开中间抽屉 |
| `long_t0` | 把字母汤罐和番茄酱罐都放进篮子 |

`dev` 和 `sealed_id` 各有 100 回合，`sealed_ood` 有 112 回合，按物体布局、机械臂初始状态、语言指令和相机视觉四类扰动分组。

## 一键自检

从 RSI Grasp 根目录执行。若已经有上游仓库，设置 `BENCHMARK` 指向固定版本的干净检出即可。

```bash
BENCHMARK="$(pwd)/../libero-rsi-bench"
git clone https://github.com/haoxixi1/libero-rsi-bench.git "$BENCHMARK"
git -C "$BENCHMARK" checkout b452ab36fb758ddd4f8374e563e69dbdafe6c83c
python3 code/libero_compare.py --benchmark "$BENCHMARK" smoke --out runs/libero-mock
```

`smoke` 用 mock 后端比较零动作和上游脚本策略，各运行 100 回合。自检中，标准预算下两者分别成功 0/100 和 98/100。这个数字只用于验证数据链路。输出目录须为新目录，便于保留每次运行的原始记录。

## 接入策略并运行物理仿真

在 Linux GPU 机器上创建 Python 3.10 环境，进入上游目录执行 `bash scripts/setup_libero_plus.sh` 安装仿真及资源，详见 [上游安装步骤](https://github.com/haoxixi1/libero-rsi-bench/blob/b452ab36fb758ddd4f8374e563e69dbdafe6c83c/README.md)。回到 RSI Grasp 根目录后，在同一 Python 环境运行评测。

- **本地 Python 类**通过 `--policy-class package.module:ClassName` 接入，支持用 `--policy-kwargs` 传 JSON 构造参数。按上游接口实现 `reset(task_meta)` 和 `act(obs_dict)`，在类上声明 `control_mode`。
- **HTTP** 通过 `--policy-url http://127.0.0.1:8001` 接入。用上游 `PolicyHTTPServer` 在模型环境启动服务，仿真和模型依赖可各自安装。模仿学习或强化学习策略可以返回单步或动作块，agentic 策略可以输出末端路点或继承 `ImperativePolicyBase`。在线 RL/RSI 交互可复用上游 `DevInteractionEnv`。动作维度、夹爪符号和观测字段见 [上游接入规范](https://github.com/haoxixi1/libero-rsi-bench/blob/b452ab36fb758ddd4f8374e563e69dbdafe6c83c/docs/INTEGRATION_GUIDE.md)。

下面以同一种控制模式的两个策略版本为例。将类名和服务端口换成自己的实现。调试时可加 `--tasks spatial_t0 --limit 2`。正式门控需要去掉这两个参数，并行保留两个版本的独立输出目录。

```bash
MUJOCO_GL=egl python3 code/libero_compare.py --benchmark "$BENCHMARK" run-dev \
  --backend libero --policy-class my_policy:IncumbentPolicy --out runs/libero-incumbent
MUJOCO_GL=egl python3 code/libero_compare.py --benchmark "$BENCHMARK" run-dev \
  --backend libero --policy-url http://127.0.0.1:8001 --out runs/libero-candidate
python3 code/libero_compare.py --benchmark "$BENCHMARK" compare \
  --incumbent runs/libero-incumbent --candidate runs/libero-candidate \
  --out runs/libero-dev-comparison.json
```

默认感知轨为 `rgbd_projection`。`noisy_keypoints` 可单独做消融，同一次配对必须使用相同感知轨。上游提供末端增量、末端绝对位姿、关节增量、绝对关节位置、相对路点和绝对路点六种控制。Fetch 的旧动作接口需要按 LIBERO 的动作和夹爪约定重写后才能使用。

## 用于下一轮 RSI 实验

碗放盘和开中间抽屉的同预算对照、单任务门控与留出评分设计见 [LIBERO 双任务 RSI 实现方案](LIBERO_RSI_PLAN.md)。

1. **冻结起始策略和实验条件。** 先跑完 `dev`，保留 `episodes.jsonl`、`summary.json` 和 `rsi_protocol.json`。输出的 `dev_feedback.json` 按任务汇总标准预算内未成功的回合，给每类结果留一个例子。超过标准预算才成功的回合标记为 `late_success`。
2. **固定候选生成预算。** 对照组从同一初始策略独立采样，C4 组根据当前保留版本的 `dev_feedback.json` 生成下一个候选。可先安排每组 2 次重复、每次 4 个候选，共 1,600 个候选评测回合。缓存初始版本的逐回合结果，跨进程累计记录初始评测、重跑及其他在线交互，遵守上游 2,000 回合预算。当前入口负责评测和生成反馈，语言模型调用及策略补丁审核由实验脚本或操作者负责。
3. **用开发集选版。** 比较器按回合 ID 配对，校验后端、感知设置、控制模式与锁定切分。只有完整的 `dev` 结果且两侧都有匹配的运行协议记录，才计算 C4 门控。门控以标准预算（1.0×）内成功为主指标，扩展预算（1.5×）单独报告。跨方法比较使用 `--compare-methods`，输出描述性结果。
4. **冻结后再跑测试。** 最终策略定版后，按上游指南由正式评测器分别导出完整的 `sealed_id` 和 `sealed_ood`，使用同一个 `compare` 命令分别汇总。测试结果用于报告成功率、成败翻转及扰动类别，门控字段为空。
5. **准备报告或答辩素材。** 使用 LIBERO 后端跑开发集时，可加 `--save-videos --save-keyframes` 导出双视角 MP4 与关键帧，MP4 编码需 FFmpeg 或可用的 ImageIO 编码器。按比较 JSON 里的改进或退步回合 ID 匹配两个版本，优先挑能看清行为差异的改进样例，并标注任务、回合 ID 和成功预算。

已验证四任务 mock、Python 类接入、回环 HTTP 接入和配对统计。真实 LIBERO-Plus 后端的开发集结果及对比录像见 [展示实验](../experiments/libero-demo/README.md)。域外迁移仍待评测。
