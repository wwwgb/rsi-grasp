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

开发闭环、环境和 API 设置见 [复现指南](START_HERE.md)。API 密钥通过环境变量提供。历史考卷的种子随包公开以便复现，未来实验使用另行冻结的新考卷。

## v2 主实验

每组一条 20 轮轨迹，初始练习卷和考卷成功率均为 31%。

| 采纳规则 | 接受 | 最终练习卷 | 最终考卷 | 有害补丁 |
| --- | ---: | ---: | ---: | ---: |
| 全部接受 | 20/20 | 26% | 16% | 7 |
| 练习卷跌超 10 个百分点才拒绝 | 14/20 | 54% | 43% | 3 |
| 严格配对检验 | 1/20 | 53% | 54% | 0 |

严格门控组的提升来自首轮。此后 19 次拒绝中，18 次的补丁没有改变练习卷上任何回合的成败。每组仅有一次运行，结果反映这三条实验轨迹。表中有害补丁数按预注册的整数口径重算，历史归档仍可离线核对。详见 [统计更正](docs/RESULTS_ERRATUM.md)。

## 项目材料

- [v2 实验结果](docs/RESULTS_v2.md)与[预注册](docs/PREREGISTRATION_v2.md)
- [双语提案](docs/PROPOSAL_bilingual.pdf)与[媒体索引](docs/MEDIA.md)
- [下一阶段计划](docs/PROJECT_PLAN.md)
- [代码和轨迹](code/) · [图表](figures/) · [仿真录像](media/)
- [课程指南](https://nlp-course-cuhksz.github.io/final-project.html)
