# RSI Grasp

本项目是香港中文大学（深圳）2026 秋季 NLP Final Project（Track A5）。冻结的语言模型阅读仿真失败报告，生成抓取策略补丁。闭环用同一批回合复测新旧控制器，并用配对 McNemar 检验决定是否保留补丁。独立密封考卷用于衡量迁移表现。

## 复现现有结果

```bash
python3 verify.py
```

离线验收使用 Python 标准库，核对历史记录、切分和逐轮采纳决定。仿真复评环境为 Python 3.10.12，可按下列命令安装依赖，再运行一条练习卷复评。

```bash
python3 -m pip install -r requirements.txt
python3 reeval.py --policy code/outbox/v2_c4_r01.py --split A
```

纯标准库单元测试可用 `python3 -m unittest code/tests/test_libero_*.py` 离线运行；完整单元测试（含 `test_protocol.py` 与 `test_search.py`）需在安装 `requirements.txt` 的仿真环境中执行 `python3 -m unittest discover -s code/tests`。

开发闭环、环境和 API 设置见 [复现指南](START_HERE.md)。API 密钥通过环境变量提供。历史考卷的种子随包公开以便复现，未来实验使用另行冻结的新考卷。

## v2 主实验

每组一条 20 轮轨迹，初始练习卷和考卷成功率均为 31%。

| 采纳规则 | 接受 | 最终练习卷 | 最终考卷 | 有害补丁 |
| --- | ---: | ---: | ---: | ---: |
| 全部接受 | 20/20 | 26% | 16% | 7 |
| 练习卷跌超 10 个百分点才拒绝 | 14/20 | 54% | 43% | 3 |
| 严格配对检验 | 1/20 | 53% | 54% | 0 |

严格门控组的提升来自首轮。此后 19 次拒绝中，18 次的补丁没有改变练习卷上任何回合的成败。每组仅有一次运行，结果反映这三条实验轨迹。表中有害补丁数按预注册的整数口径重算，历史归档仍可离线核对。详见 [统计更正](docs/RESULTS_ERRATUM.md)。

## v3 Flash 正式对照

新密封考卷的 CaPV0 基线为 34%。独立采样两次均为 56%，C4 迭代两次为 92% 和 98%。每条轨迹使用 20 次 Flash 请求。两组平均考卷成功率相差 39 个百分点，每组有两次重复。

```bash
python3 code/report_v3.py experiments/v3-flash
```

- [正式结果与预算](docs/RESULTS_v3.md) · [轨迹和冻结策略](experiments/v3-flash/) · [练习卷松爪诊断](docs/V3_DEV_CASES.md)

## LIBERO 多任务扩展

RSI Grasp 可以接入 LIBERO-RSI Bench 的四个机械臂任务，在相同回合上配对比较策略，导出按任务归纳的开发集失败反馈，并按四类扰动汇总域外测试结果。策略可以通过本地 Python 类或 HTTP 接入。四任务 mock 和两种接入方式已通过验证。真实仿真的碗放盘对照和抽屉展示见 [LIBERO 展示实验](experiments/libero-demo/README.md)。环境配置与接口见 [LIBERO 扩展指南](docs/LIBERO_EXTENSION.md)。

碗放盘和开中间抽屉已完成同预算对照及域内留出测试。C4 相对独立采样的平均留出成功率在碗放盘低 4 个百分点、在开抽屉高 36 个百分点。见 [双任务正式实验](experiments/libero-rsi/README.md)和 [实现方案](docs/LIBERO_RSI_PLAN.md)。离线复核 LIBERO 成绩表需先按 [LIBERO 扩展指南](docs/LIBERO_EXTENSION.md) 检出固定上游仓库至 `$BENCHMARK`，再运行 `python3 code/report_libero_rsi.py --benchmark "$BENCHMARK" --run experiments/libero-rsi`。

## 项目材料

- [课程交付清单](docs/DELIVERABLES.md)
- [期末报告 PDF](output/pdf/rsi-final-report.pdf) · [A2 海报 PDF](output/pdf/rsi-poster.pdf)
- [可编辑 LaTeX 报告](docs/latex/rsi-final-report.tex) · [可编辑 LaTeX 海报](docs/latex/rsi-poster.tex)
- [产物总清单与用途](docs/ARTIFACTS.md)
- [v2 实验结果](docs/RESULTS_v2.md)与[预注册](docs/PREREGISTRATION_v2.md)
- [双语提案](docs/PROPOSAL_bilingual.pdf)与[媒体索引](docs/MEDIA.md)
- [下一阶段计划](docs/PROJECT_PLAN.md)
- [v3 冻结协议与执行入口](docs/PREREGISTRATION_v3.md) · [课程提案](docs/COURSE_PROPOSAL_v3.md) · [报告草稿](docs/COURSE_REPORT_DRAFT.md)
- [代码和轨迹](code/) · [图表](figures/) · [仿真录像](media/)
- [课程指南](https://nlp-course-cuhksz.github.io/final-project.html)
