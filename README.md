# 期末速成 · final-exam-sprint

把一门课的课件、教材、往年卷丢进去，输出能直接打印、直接背、直接做的备考成品。

An agent skill that turns raw course material into exam-ready artifacts: a weighted topic table, worked model problems, timed A4 practice papers, recall drills, question-node maps, and a one-page cram sheet. Built for university finals.

MIT · 无依赖 · 仅需 Python 3 · 内置校验脚本

## 它解决什么问题

期末 AI 教程大多产出三类东西：摘要、学习计划、鸡汤。这三样到了考场上都没用，因为它们都不回答同一个问题——**这门课到底考什么，我怎么在有限时间里把它练会。**

这个 skill 只做那一件事，并且给每一步设了可判定的完成标准。

## 和常见三类 skill 的差别

| 类型 | 典型产出 | 缺什么 |
|---|---|---|
| 摘要型 | 把课件压缩成要点 | 不知道哪条会考 |
| 计划型 | 排一张学习时间表 | 计划本身不产出能力 |
| 排版型 | 把资料压成一页纸 | 压完了还是不会做 |
| **本 skill** | 考点清单 → 母题 → 变式卷 → 抽背 → 收口 | 每一步有数字闸门，过不了不放行 |

差别不在流程长，在于**产物可验收**：考点清单有固定六列并能被脚本校验，A 档硬性不超过 30%，正确率低于 70% 不许做新题。

## 安装

**Claude Code / Codex 类**：把整个仓库放进 skills 目录。

```bash
git clone https://github.com/pHEnoMEnoN-Cheng/final-exam-sprint.git \
  ~/.claude/skills/final-exam-sprint
```

**豆包工作 / 其他平台**：把仓库放进对应的 skills 目录；或直接把 `SKILL.md` 全文粘进系统提示词，`references/` 按需附上。

## 30 秒上手

```
材料力学，12月20日考，闭卷，有往年卷，资料在附件。
```

它先出考点清单，再出分流结论和第一件成品，不问第二次。

## 产出什么

| 成品 | 形式 | 验收线 |
|---|---|---|
| 考点清单 | CSV，六列 | 脚本 PASS，A 档 ≤30% |
| 母题卡 | 步骤/依据/易错点 三行 | 不看答案能复述三步 |
| A4 变式卷 | 题目页 + 答案页分离 | 打印即可做，答案页不泄题 |
| 问答对清单 | 一考点一行，4 要点 | 遮住答案能凭关键词复述 |
| 问题式导图 | 节点是问题 | 只看节点能自答 |
| 考前一张纸 | 10 + 3 + 2 | 考前 1 小时只读这一页 |

## 流程

```
清点资料 → 判形态
   ├─ 课件读不下去 → 讲义化（条件触发）
   ├─ 建骨架：六列考点清单
   ├─ 分流：计算≥40% → C 线｜背诵≥50 且计算<20% → D 线｜概念机理 → E 线
   │     混合课 70/30｜≤3 天 → 真题+错题
   ├─ C：母题 → 变式卷 → 限时 → <70% 回炉
   ├─ D：问答对 → 朗读稿 → 抽背 → 错题库清空才推进
   ├─ E：问题式导图 → 费曼挑漏洞 → 回教材补环
   └─ 收口：错题前 20% + 一页纸 → 归档
```

## 边界

适用于大学笔试类课程，闭卷、开卷、机考、口试都有对应改法（见 `references/workflow.md` 第 8 节）。

不适用于纯实验报告课、纯论文设计课——这类课评分靠过程与答辩，硬套流程只会浪费时间。遇到会直接说明并退出。

## 目录

```
.
├── SKILL.md                  主流程与硬约束
├── agents/                   豆包与 OpenAI 显示配置
├── references/
│   ├── workflow.md           判据、边界情况、失败模式
│   ├── outputs.md            六类成品的 schema 与验收
│   ├── calibration.md        权重算法、阈值校准、不该用的课
│   ├── prompts.md            各产线可直接粘贴的指令
│   └── example.md            材料力学完整小样本
├── assets/
│   ├── exam-blueprint.csv    考点清单模板
│   ├── error-bank.csv        错题库模板
│   └── one-pager.md          一页纸版式
└── scripts/
    └── validate_blueprint.py 考点清单校验（六列 / 档位 / A 档占比 / 重复 / 推断标注）
```

## 校验脚本

```bash
python3 scripts/validate_blueprint.py 考点清单.csv
python3 scripts/validate_blueprint.py 考点清单.csv --no-past-papers
```

输出 `PASS 7 个考点｜A 2 (29%)｜B 3｜C 2`，或逐行列出问题并以退出码 1 结束。无真题时加 `--no-past-papers`，它会强制每条依据标注「推断」，防止伪造权重。

## License

MIT。拿去改，改完记得把闸门留住——流程可以简化，阈值不能删。
