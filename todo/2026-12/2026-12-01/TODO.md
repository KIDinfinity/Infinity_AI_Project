# 2026-12-01 周二 · TODO

> 共 2 个 plan 有今日任务

## AI — plan_ai

📂 [打开源 PLAN.md](../../../plan/plan_ai/phase_02/week_10/day38_20261201/PLAN.md)

**Day 38 · 2026-12-01 · Week 10 Task 2：Research Agent 报告 + SSE 步骤事件**

### 🎯 今天一件事

把 v0 循环的结尾换成结构化的 `ResearchReport`（来源 [S1] 由代码登记、可追溯到 KB chunk / URL / 仓库路径），并通过 `POST /v1/agent/run` 以 SSE 推送全部步骤事件、把运行落 SQLite。

不碰：前端页面（Day39）、LangGraph（W11）、记忆与审批（W12）、trace/span 表（W15）。

### ✅ 验收对齐

- [ ] `ResearchReportDraft`（LLM 输出）与 `ResearchReport`（代码组装，含 `sources`）两个模型
- [ ] `report.build_source_table()`：从 observations 去重生成 S1…Sn；`validate_draft()` 剔除不存在的 Sx，无来源的发现降级到 `open_questions`（单测）
- [ ] `prompts/synthesizer.v1.md` 含冲突检测规则；`render_markdown()` 输出结论在前的 Markdown
- [ ] `POST /v1/agent/run` SSE 事件 8 类齐全，异常时发 `error` 并把 run 置为 `failed`
- [ ] `AgentRun` / `AgentStep` 表落库，`GET /v1/agent/runs/{id}` 返回 run + steps
- [ ] `docs/api.md` 写清事件 schema；已 push

### ⏱ 时间块

| 时间        | 优先级 | 内容                                                            |
| ----------- | ------ | --------------------------------------------------------------- |
| 0–25 min    | P0     | 报告模型 + `report.py`（来源登记 / 校验 / 渲染）+ 单测          |
| 25–40 min   | P0     | `synthesizer.v1.md` + `steps.synthesize()`，替换 `final_answer` |
| 40–55 min   | P0     | `AgentRun` / `AgentStep` 模型                                   |
| 55–85 min   | P0     | `routes/agent.py` SSE + 落库，curl 验证                         |
| 85–100 min  | P1     | `GET /v1/agent/runs/{id}` + `docs/api.md`                       |
| 100–115 min | P1     | 跑 2 个真实任务，看报告质量                                     |
| 115–120 min | P0     | 提交                                                            |

时间不足时最低保留：报告模型 + 来源校验 + SSE 接口（AgentStep 表可推迟到 Day39 开头）。

---

## 📘教资 — plan_teach

📂 [打开源 PLAN.md](../../../plan/plan_teach/phase_01/week_04/day02_20261201/PLAN.md)

**Day02 · 2026-12-01 · Week04 · 教学过程**

### 🎯 今日知识点

- **知识点1：教学过程的本质：一种特殊的认识过程**：特殊性体现在间接性（学间接经验为主）、引导性（有教师指导）、简捷性（短时间内接受认识成果）、教育性。辨析题常考'教学过程就是一般认识过程'，错误，需说明特殊性。
- **知识点2：教学过程基本规律（4条）**：①间接经验与直接经验相统一 ②掌握知识与发展能力相统一 ③教师主导与学生主体相统一 ④传授知识与思想教育相统一。材料分析题常给偏重一方忽视另一方的案例，要求指出违背的规律并说明改进。

### ⏱ 30 分钟安排

| 时间 | 内容 |
| --- | --- |
| 0–5 min | 回顾上一次笔记 / 速览本日知识点清单 |
| 5–25 min | 精读详解 + 标记重点（逐条过一遍，易混淆处做标记） |
| 25–30 min | 自测 1–2 题（对照常考题型出题）或口述默写本日要点 |

### 🎯 与目标的关系

- 所属阶段：基础学习（Week01–10）（按 7 章知识点框架逐章系统学习一遍，覆盖全部考点。）
- 阶段里程碑：M1：Week10 末（2027-01-14）完成全部 7 章第一轮学习
- 最终目标：2027-03-07 教师资格证笔试 科目二《教育知识与能力》（中学）考出 85–90 分（及格线 75 分）

