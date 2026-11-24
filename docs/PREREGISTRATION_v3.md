# v3 预注册与执行协议

冻结日期为 2026 年 11 月 19 日。v2 数据用于提出问题。v3 的密封种子已抽样并写入私有文件，SHA-256 见 [冻结凭证](V3_HOLDOUT.json)，尚未评估任何策略。

## 正式运行修订（2026 年 11 月 19 日）

用户指定正式比较使用 `deepseek-flash`。两组从 CaPV0 重新分别运行两条 20 轮轨迹，原 Pro 轨迹作为探索记录单列。除模型标识外，以下实验设计和预算保持一致。原密封集未评分，因此继续使用同一哈希。运行目录为 `.rsi-private/v3-flash`。

## 研究问题和对照

比较固定预算下的两套搜索流程。独立条件每轮读同一份 CaPV0 源码和失败归因。最终选择通过相对 CaPV0 的双侧精确 McNemar 检验（p < .05 且正向翻转更多）、练习卷成功率最高的候选。并列选最早一轮，没有合格候选时提交 CaPV0。迭代条件沿用 C4，根据当前保留策略和拒绝历史生成候选。通过同样的配对门控后更新当前策略，并提交最后保留版。

每组各两次模型运行，按独立 1、迭代 1、独立 2、迭代 2 的顺序并行启动，减少两组之间的 API 时段差异。每次 20 次请求，共 80 次。最初尝试的模型标识为 deepseek-v4-pro，正式对照改用 deepseek-flash。提供方在运行日将此别名映射至 DeepSeek-V4.1-Flash-1017。固定思考模式为开启且推理强度为 high、每次输出上限 32768 tokens、基线 CaPV0、练习卷 A、观测噪声 0.01 m、三道冒烟回合和 20 行补丁上限。每轮最多一次请求，传输失败、无效候选和重复候选均算入预算，保留日志并统计实际完成情况。若服务端没有可用的随机种子控制，则以不同请求的独立运行作为两次重复，并说明这一限制。请求沿用历史温度参数 0.8。该值作为请求配置记录。计算量以请求数和输出上限匹配。实际 token 和通过前置条件的全量评测次数可能不同。

[DeepSeek Chat Completions 接口文档](https://api-docs.deepseek.com/api/create-chat-completion/) · [模型版本与定价](https://api-docs.deepseek.com/quick_start/pricing/)

## 密封集与指标

从此前未用过的整数种子范围均匀抽取 100 个不同种子。所有最终候选及其源码哈希锁定后，用同一密封集一次性评估 CaPV0 和最终版本。先算各运行相对 CaPV0 的密封卷成功率提升，再报告四条运行各自的结果及每组均值和范围。用每组两次运行的均值作描述性比较，结果持平或方向不一致时如实呈现。每组只有两条轨迹，缺少足够的运行级样本来精确估计总体差异。

副指标包括密封增益减练习卷增益、零成败翻转的轮次、无效与重复候选、实际 token、API 请求错误、耗时和费用。旧的密封卷结果单独作为 v2 历史证据。报告按原规则仅将超过 1 个百分点的跌幅计作有害，并注明 [v2 计数更正](RESULTS_ERRATUM.md)。

## 执行入口

在项目根目录执行。模型提案阶段只使用可见数据。把私有种子文件保存在提案运行环境无法访问的位置，并在完成锁定后交给评分环境。代码检查和冒烟属于候选校验。本次运行使用 macOS 隔离子进程评估生成的 Python 代码。子进程禁用网络，限制读取与写入路径，也没有 API 密钥。以下脚本假定当前账户能启动该隔离子进程。

```bash
export RSI_ARTIFACTS="$PWD/.rsi-private/v3-flash"
bash code/run_v3.sh
SEALED_UNLOCK=1 python3 code/experiment_v3.py score --private-seeds /path/to/private/v3-holdout.json
```

输出包含每轮提示词、原始响应、评测决策、最终策略、锁定清单和密封结果。评分标记创建后如果进程失败，记录故障并在报告中披露协议偏离，再决定后续处理。

## Protocol deviation

The initial Pro run ended with a provider billing interruption before the holdout was used. Its archived responses are exploratory. Formal runs are restarted with Flash. The recovery code may resume an interrupted Flash run only with matching model and settings. [Billing interruption](V3_BILLING_INTERRUPTION.md)
