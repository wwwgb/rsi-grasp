# 改写记录：把 proposal 从"术语体"改成"人话体"

时间 2026-11-16 · 对象 `PROPOSAL.md` / `PROPOSAL_bilingual.md`（及 pdf/docx/html）
原稿备份 `*.before-plain.md` 和 `*.before-robot.md` 可从 Git 历史恢复。

---

## 1. 结论

**字数减 5%（1005 → 952 词），方法名归零，信息量不减。**
原稿 8 个方法/统计术语（McNemar、α、strata、no-op rate、give-back、throughput、
specification-gaming、point estimate）全部换成"做什么"的描述。
关键数字（31/31、−28/+26、20 行、61 次、11 s、11 h、σ=10 mm、sha256）一个没动。

## 2. 诊断

`paper_check.py` 给 32/100，扣分全在结构项（缺摘要/关键词/参考文献、篇幅 4156 < 6000）。
这是**体裁不匹配**，不是质量问题：脚本按"论文全文九要素"计分，而本件是课程要求的一页开题报告
（八要素 + 一页硬约束）。有参考价值的两项是：

- **D 学术语言 10/10**：无黑名单词（"我们认为""众所周知""毫无疑问"），改写成白话后仍然成立。
- **B 引用 10/20**：暴露真问题——正文有 8 处 author-year 引用，却没有文献表。已补一行简写
  References（7pt，占 2–3 行），完整条目留给提交附录。

## 3. 四维人工自检（scoring-rubric.md）

| 维度 | 分 | 依据 |
|---|---|---|
| A 创新性/贡献 | 84 | RQ 一句加粗问句；只有一条改动（换接受规则）；主指标直接回答 RQ |
| B 严谨性/方法 | 88 | 任务、模型、温度、调用次数、切分方式、哈希、行数上限齐全；pilot 注明"已废弃切分，仅作动机" |
| C 文献/对话 | 84 | 三条线（文本自我改进 / 机器人自改进 / 评测统计），每条对应一个缺口；补了简写文献表 |
| D 写作/结构 | 88 | 八节齐全、段落单论点、短句为主；References 与披露分离 |

任一维度 ≥80，人工门禁通过。

## 4. 术语 → 白话对照

| 原稿 | 改后 | 理由 |
|---|---|---|
| paired exact McNemar test, α = .05 | compare the same 100 episodes before and after; keep only if clearly more flipped from fail to pass than the other way | 说动作，不报名词 |
| α = .05（正文） | the gap must be larger than chance produces 19 times out of 20 | 同一个门槛，不用希腊字母 |
| sealed split | the exam sheet（考卷） | 读者一看就懂封存关系 |
| significance test / point estimate | a simple statistical check | 标题层面降低门槛 |
| throughput | how many rounds does that caution cost | 换成可数的东西 |
| strata | grouped by which reference controllers pass | 说分组依据 |
| no-op rate | how often a patch changed nothing | 直译动作 |
| peak-to-final give-back | how far the exam score fell back from its peak | 直译动作 |
| specification-gaming | （删除） | 没有独立论证作用，只增加名词负担 |
| discordant episodes | flipped from fail to pass / the other way | 说翻转方向 |

保留的专名只有两类：**具体工具**（MuJoCo、FetchPickAndPlace、deepseek-v4-pro、HumanEval+）
和**被比较的工作**（RoboCat、Eureka、Code as Policies、STOP…）。这两类无法也无需翻译。

## 5. 措辞修正（anti-defensive-writing）

| 原稿 | 问题 | 改后 |
|---|---|---|
| The pilot also falsified our first guess — … | 自曝"猜错了"，替审稿人递刀 | The pilot also showed what actually breaks.（同一事实，改成发现） |
| has been falsified / we were wrong 类表述 | 过程叙事 | 只留结论：坏补丁把控制器改坏，两卷同塌 |
| 长复合句（一句套两个从句） | 读者需要回读 | 拆成 2–3 个短句，每句一个事实 |

未删的负面信息（按要求保留）：pilot 数字来自废弃切分、无门控条件的峰值回吐、
fallback 的存在。这些是**实质限制**，不是自我削弱，删了才是失真。

## 6. 待核项

1. `<members>` / `<email>` 未填（英文页与中文页各一处）。
2. 8 条简写文献需在提交附录补全卷期页码；本页刻意不写 arXiv 编号，避免记错编号造成假引用。
3. "19 times out of 20" 是 α = .05 的口语化表达，若老师要求精确写法，把 §5 末句换回
   "paired exact test at α = .05" 即可（其余不动）。
4. 中文页引号统一为「」，英文页为弯引号 “ ”，两页风格不同是有意的排版选择。
