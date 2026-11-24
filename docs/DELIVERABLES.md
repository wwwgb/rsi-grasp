# RSI Grasp 课程交付清单

## 课程提交

| 产物 | 用途 |
| --- | --- |
| [英文期末报告 PDF](../output/pdf/rsi-final-report.pdf) | 评阅版。含三个任务的留出对照、开发集与留出集增益差、成本、失败分析、个人贡献和 AI 使用说明。内嵌 7 段 MP4，可从 PDF 阅读器的附件面板打开。 |
| [英文 A2 海报 PDF](../output/pdf/rsi-poster.pdf) | 打印与现场展示。包含 Fetch 主结果、LIBERO 两任务留出对照和仿真关键帧。 |
| [A5 任务包 ZIP](../output/rsi-a5-task-bundle.zip) | 可解压的代码、评测归档、版本记录、说明和展示材料。 |
| [仓库 README](../README.md) · [复现指南](../START_HERE.md) | 代码交付入口。说明环境、运行命令、结果位置和历史实验口径。 |

课程要求英文报告正文最多六页，并通过 GitHub 提供代码及复现命令。报告为 5 页，采用课程 Overleaf 模板所用的 NeurIPS 2024 样式。海报为单页 A2。项目使用私有 GitHub 仓库。助教访问验证和课程平台提交单独办理。[课程交付要求](https://nlp-course-cuhksz.github.io/final-project.html#deliverables) · [GitHub 仓库](https://github.com/wwwgb/rsi-grasp)

## 答辩材料

- [四分钟英文讲稿](POSTER_PITCH_DRAFT.md)
- [Fetch C4 主案例录像](../media/flash_c4_seed2290_comparison.mp4)
- [LIBERO 碗放盘录像](../experiments/libero-demo/presentation/dev_000-manual-comparison.mp4)
- [LIBERO 开抽屉录像](../experiments/libero-demo/presentation/dev_052-drawer-comparison.mp4)
- [全部录像和关键帧索引](MEDIA.md)

## 实验与可编辑源文件

| 产物 | 用途 |
| --- | --- |
| [Fetch 正式实验归档](../experiments/v3-flash/README.md) · [结果及预算](RESULTS_v3.md) | 复核四条轨迹、冻结策略和密封分数。 |
| [LIBERO 正式实验归档](../experiments/libero-rsi/README.md) · [正式成绩与成本](../experiments/libero-rsi/RESULTS_ID.md) | 复核 8 条正式轨迹、56 次模型请求、250 个域内留出回合及逐回合成败翻转。 |
| [LIBERO 探索性实验](../experiments/libero-demo/README.md) · [四组参数消融](../experiments/libero-demo/ABLATION.md) | 了解早期 0/25 的失败、人工消融如何达到 22/25，以及各段展示录像的来源。 |
| [LaTeX 报告](latex/rsi-final-report.tex) · [LaTeX 海报](latex/rsi-poster.tex) · [构建脚本](latex/build.sh) | 使用 Tectonic 与 pypdf 重新生成两个 PDF 和报告的录像附件。 |
| [项目产物索引](ARTIFACTS.md) | 查找历史实验、提案、诊断和媒体材料。 |

## 从任务包复核主表

在解压目录中执行以下命令。将 `BENCHMARK` 指向按 [LIBERO 安装说明](LIBERO_EXTENSION.md)检出的固定版本。两个命令只读取归档，可离线核对评测日志、逐回合成绩与冻结校验。独立目录中的实测输出与两份归档报告逐字一致。

```bash
python3 code/report_v3.py experiments/v3-flash
python3 code/report_libero_rsi.py --benchmark "$BENCHMARK" --run experiments/libero-rsi
```

真实仿真复跑的依赖和入口见 [Fetch 复现指南](../START_HERE.md)及 [LIBERO 执行方案](LIBERO_RSI_PLAN.md)。Fetch 私有留出种子由团队保存，用于授权复核。
