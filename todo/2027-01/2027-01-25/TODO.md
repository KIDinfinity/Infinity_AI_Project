# 2027-01-25 周一 · TODO

> 共 4 个 plan 有今日任务

## AI — plan_ai

📂 [打开源 PLAN.md](../../../plan/plan_ai/phase_03/week_18/day60_20270125/PLAN.md)

**Day 60 · 2027-01-25 · Week 18 Task 1：主场景包工作流实现**

### 🎯 今天一件事

用 LangGraph 实现 SP-B 场景图（7 节点 + self_check 回边 + human_review interrupt + 幂等 create_issues），暴露 `POST /v1/scenarios/{sp}/runs`，3 个样例跑通。

不碰：前端页面（Day61）、认证 / 多空间（W19）、评测集（W20）、第二个场景包。

### ✅ 验收对齐

- [ ] `schemas.py`：ParsedRequirement / Task / TaskBreakdown / SelfCheck 四个模型，Task 含 `estimate_hours` 与 `acceptance_criteria: list[str]`
- [ ] `prompts/` 下 3 个版本化 prompt：`parse.v1.md`、`breakdown.v1.md`、`self_check.v1.md`
- [ ] `graph.py` 7 节点编译通过；`pytest tests/scenarios` 通过（回边上限 + 幂等 2 个测试）
- [ ] `POST /v1/scenarios/sp_b/runs` 对 3 个样例返回 `status=awaiting_approval` 与草案
- [ ] `POST /v1/scenarios/runs/{run_id}/resume`（approve）后 Gitea 出现 Issue；再次 resume 不重复
- [ ] `app/scenarios/README.md` 有 SP-C / SP-D / SP-E 节点替换对照表

### ⏱ 时间块

| 时间        | 优先级 | 内容                                                                       |
| ----------- | ------ | -------------------------------------------------------------------------- |
| 0–15 min    | P0     | schemas.py                                                                 |
| 15–30 min   | P0     | 3 个 prompt（AI 起草，自己改规则）                                         |
| 30–70 min   | P0     | graph.py 节点 + 边 + interrupt + 幂等                                      |
| 70–90 min   | P0     | routes/scenarios.py + 3 样例 curl                                          |
| 90–105 min  | P1     | 2 个单测                                                                   |
| 105–115 min | P1     | 替换对照表 README                                                          |
| 115–120 min | P0     | 提交                                                                       |
| 顺延        | P2     | LLM 版 self_check（今天可先规则版）、MCP 工具 `scenario_spb_run` → Backlog |

时间不足时最低保留：graph 跑到 interrupt + resume 后 create_issues（可 dry-run）+ 1 个端点。

---

## 🎸吉他 — plan_guitar_rumbling

📂 [打开源 PLAN.md](../../../plan/plan_guitar_rumbling/phase_02/week_09/day41_2027-01-25/PLAN.md)

**Day 41 · 2027-01-25 · Week 09 · Verse B Rhythm1 m59-62**

### 🎯 今天一件事

聚焦「Verse B Rhythm1 m59-62」：练 第 59-62 小节，达成下面的验收勾选项。

不碰：Solo 旋律、Clean 分解、提速。

### ✅ 验收对齐

- [ ] 当日小节和弦切换干净、闷音到位、节奏对齐节拍器

### ⏱ 时间块

| 时间 | 优先级 | 内容 |
| --- | --- | --- |
| 0–5 min | P0 | 热身：手腕/手指放松 + 空弦慢拨 |
| 5–40 min | P0 | 主练：Verse B Rhythm1 m59-62（第 59-62 小节） |
| 40–50 min | P0 | 复习：前一天/上一段已学内容，保持手感 |
| 50–60 min | P1 | 总结：写完成记录 + 标注明日重点 |

时间不足时最低保留：右手闷音节奏型 + 2 个和弦切换各 60bpm 3 遍。

---

## 🎹钢琴 — plan_piano

📂 [打开源 PLAN.md](../../../plan/plan_piano/phase_02/week_09/day41_20270125/PLAN.md)

**Day 41 · 2027-01-08 · Week 06 · 第3页 第3-4行双手合 + 全页串联**

### 🎯 今天一件事

聚焦「第3页 第3-4行双手合 + 全页串联」：练 第64–79小节，达成下面的验收勾选项。

不碰：提速（Phase 3 才碰）、表现力打磨（Week 11 才碰）。

### ✅ 验收对齐

- [ ] 第64–79小节 左手单独弹顺（50bpm，连续 2 遍无错）
- [ ] 第64–79小节 双手极慢合（40-50bpm）对齐拍点
- [ ] 第64–79小节 双手连弹 2 遍无错音错拍

### ⏱ 时间块

| 时间 | 优先级 | 内容 |
| --- | --- | --- |
| 0–5 min | P0 | 热身：右手复习前页 + 左手伴奏型复习 |
| 5–40 min | P0 | 主练：第3页 第3-4行双手合 + 全页串联（第64–79小节） |
| 40–50 min | P0 | 复习：昨天/上一周已学段落，保持手感 |
| 50–60 min | P1 | 总结：写完成记录 + 标注明日重点 |

时间不足时最低保留：左手单独弹顺 + 第64–79小节 前 4 小节双手对齐。

---

## 📘教资 — plan_teach

📂 [打开源 PLAN.md](../../../plan/plan_teach/phase_01/week_06/day01_20270125/PLAN.md)

**Day01 · 2027-01-25 · Week06 · 学习理论人物与流派对应表精练**

### 🎯 今日知识点

### 知识点1：巴甫洛夫、斯金纳、班杜拉、布鲁纳、奥苏贝尔、加涅 核心观点对应表

- 常考题型：单选题
- 详解：与教育学人物题型相同，需建立'人物→理论流派→核心概念'匹配记忆，尤其注意巴甫洛夫（经典性条件作用）、斯金纳（操作性条件作用）、班杜拉（社会学习）三者实验范式的区别。

### 知识点2：人物-理论-核心概念匹配题 10 题

- 常考题型：单选题
- 详解：完成后统计错题，标红薄弱人物纳入 Week07 查漏补缺清单。

### ⏱ 30 分钟安排

| 时间 | 内容 |
| --- | --- |
| 0–5 min | 回顾上一次笔记 / 速览本日知识点清单 |
| 5–25 min | 精读详解 + 标记重点（逐条过一遍，易混淆处做标记） |
| 25–30 min | 自测 1–2 题（对照常考题型出题）或口述默写本日要点 |

### 🎯 与目标的关系

- 所属阶段：基础学习（Week01–06）（按 7 章知识点框架逐章系统学习一遍，覆盖全部考点。）
- 阶段里程碑：M1：Week06 末（2027-01-28）完成全部 7 章第一轮学习
- 最终目标：2027-03-07 教师资格证笔试 科目二《教育知识与能力》（中学）考出 85–90 分（及格线 75 分）

---
