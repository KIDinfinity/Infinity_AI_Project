# 2026-12-02 周三 · TODO

> 共 2 个 plan 有今日任务

## AI — plan_ai

📂 [打开源 PLAN.md](../../../plan/plan_ai/phase_02/week_10/day39_20261202/PLAN.md)

**Day 39 · 2026-12-02 · Week 10 Task 3：Agent 时间线 UI + 简历 v0（v0.7）**

### 🎯 今天一件事

做出 WorkPilot 的 Agent 页面：输入任务 → 竖向时间线实时展示每一步 → 最终报告与来源；用 10 个任务冒烟留下 v0 基线，建好三版简历骨架，打 tag `v0.7.0`。

不碰：审批卡片（Day45）、Trace / Ops 看板（W15）、LangGraph（W11）、新 UI 组件库。

### ✅ 验收对齐

- [x] `src/lib/sse.ts` 抽出通用 `readSSE()`，`useStreamingAnswer` 改为复用它且聊天页仍正常
- [x] `useAgentRun` hook：start / stop、events、status、汇总 tokens 与成本
- [x] 时间线：按事件类型显示图标与标题；tool_call + tool_result 合并为一项，参数与结果可折叠；显示耗时与 tokens/成本
- [x] 工具结果以 `<pre>` 纯文本渲染；报告用 react-markdown + rehype-sanitize；来源 URL 可点击（`rel="noopener noreferrer"`）
- [x] `eval/datasets/agent_smoke.jsonl` 10 任务 + 冒烟报告
- [x] `career/resume/` 三份简历骨架，每份 ≥3 条 bullet
- [x] tag `v0.7.0` 推送 Gitea + GitHub；周复盘已填

### ⏱ 时间块

| 时间        | 优先级 | 内容                                                                 |
| ----------- | ------ | -------------------------------------------------------------------- |
| 0–15 min    | P0     | 抽 `readSSE()` + `useAgentRun`                                       |
| 15–55 min   | P0     | `AgentTimeline` / `TimelineItem` / `ReportView` + `AgentPage` + 路由 |
| 55–75 min   | P0     | 10 任务冒烟（脚本跑，边跑边做简历）                                  |
| 60–85 min   | P1     | 三版简历骨架（与冒烟并行）                                           |
| 85–95 min   | P0     | tag `v0.7.0` + push                                                  |
| 95–110 min  | P1     | 录 30–60 秒演示 GIF；周复盘                                          |
| 110–120 min | P2     | 时间线「复制 run_id」「重新运行」按钮                                |

时间不足时最低保留：时间线（不折叠）+ 报告 + 5 任务冒烟 + ai-engineer 一份简历 + tag。

---

## 📘教资 — plan_teach

📂 [打开源 PLAN.md](../../../plan/plan_teach/phase_01/week_04/day03_20261202/PLAN.md)

**Day03 · 2026-12-02 · Week04 · 教学工作的基本环节**

### 🎯 今日知识点

- **知识点1：备课的三个工作与三种计划**：三个工作：钻研教材、了解学生、设计教法；三种计划：学期（学年）计划、课题（单元）计划、课时计划。简答题常问'教师备课应做哪些工作'。
- **知识点2：上课、课外作业、课外辅导、学业成绩的检查评定**：上课是教学工作的中心环节；作业要求精选适量难易适中；成绩评定方法包括观察法、测验法、调查法。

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

