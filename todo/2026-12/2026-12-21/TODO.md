# 2026-12-21 周一 · TODO

> 共 4 个 plan 有今日任务

## AI — plan_ai

📂 [打开源 PLAN.md](../../../plan/plan_ai/phase_02/week_13/day46_20261221/PLAN.md)

**Day 46 · 2026-12-21 · Week 13 Task 1：MCP Server（stdio）+ Inspector**

### 🎯 今天一件事

在 `~/lab/workpilot/apps/mcp-server` 用官方 MCP Python SDK（FastMCP）写出 WorkPilot MCP Server（stdio），提供 `kb_search` / `kb_ask` / `gitea_repo_read` 三个只读工具，并在 MCP Inspector 中调用成功。

不碰：VS Code / Claude Desktop 接入、streamable-http、鉴权、MCP Client（都是 Day47）；OAuth、sampling、elicitation。

### ✅ 验收对齐

- [ ] `apps/mcp-server` 为独立 uv 项目，`uv run server.py` 可启动（stdio 下无任何 stdout 日志输出）
- [ ] Inspector Tools 页列出 `kb_search`、`kb_ask`、`gitea_repo_read` 3 个工具，各调用成功一次
- [ ] `POST /v1/tools/invoke` 调 `gitea_issue_create` 返回 403，pytest 通过
- [ ] `grep -rn "from app" apps/mcp-server/*.py` 无输出（证明未 import 后端内部代码）
- [ ] 代码已 push 到 Gitea

### ⏱ 时间块

| 时间        | 优先级 | 内容                                                                 |
| ----------- | ------ | -------------------------------------------------------------------- |
| 0–15 min    | P0     | 读 MCP 架构文档，口述 Host/Client/Server 与三原语                    |
| 15–40 min   | P0     | 后端：`/v1/kb/search`（若无）+ `/v1/tools/invoke`（read-only）+ 测试 |
| 40–80 min   | P0     | `apps/mcp-server`：uv init + `server.py` 三个工具                    |
| 80–100 min  | P0     | Inspector 调用 3 个工具，记录输入输出                                |
| 100–112 min | P2     | resource `workpilot://docs/{doc_id}` + prompt `research_brief`       |
| 112–120 min | P0     | README + 提交                                                        |

时间不足时最低保留：`kb_search` 一个工具 + Inspector 调通 + 提交。

---

## 🎸吉他 — plan_guitar_rumbling

📂 [打开源 PLAN.md](../../../plan/plan_guitar_rumbling/phase_01/week_04/day16_2026-12-21/PLAN.md)

**Day 16 · 2026-12-21 · Week 04 · Verse A Rhythm1 m13-16**

### 🎯 今天一件事

聚焦「Verse A Rhythm1 m13-16」：练 第 13-16 小节，达成下面的验收勾选项。

不碰：Solo 旋律、Clean 分解、提速。

### ✅ 验收对齐

- [ ] 当日小节和弦切换干净、闷音到位、节奏对齐节拍器

### ⏱ 时间块

| 时间 | 优先级 | 内容 |
| --- | --- | --- |
| 0–5 min | P0 | 热身：手腕/手指放松 + 空弦慢拨 |
| 5–40 min | P0 | 主练：Verse A Rhythm1 m13-16（第 13-16 小节） |
| 40–50 min | P0 | 复习：前一天/上一段已学内容，保持手感 |
| 50–60 min | P1 | 总结：写完成记录 + 标注明日重点 |

时间不足时最低保留：右手闷音节奏型 + 2 个和弦切换各 60bpm 3 遍。

---

## 🎹钢琴 — plan_piano

📂 [打开源 PLAN.md](../../../plan/plan_piano/phase_01/week_04/day16_20261221/PLAN.md)

**Day 16 · 2026-12-14 · Week 03 · 第3页 第3-4行 右手慢练**

### 🎯 今天一件事

聚焦「第3页 第3-4行 右手慢练」：练 第56–59小节，达成下面的验收勾选项。

不碰：左手伴奏、双手合奏（Phase 2 才碰）、提速（Phase 3 才碰）。

### ✅ 验收对齐

- [ ] 第56–59小节 右手慢速（50-60bpm）连续 3 遍无错音、无错拍
- [ ] 第56–59小节 指法已固定并用铅笔标注
- [ ] 第56–59小节 能默弹一遍（背谱）

### ⏱ 时间块

| 时间 | 优先级 | 内容 |
| --- | --- | --- |
| 0–5 min | P0 | 热身：C 大调 + G 大调音阶，60-70bpm |
| 5–40 min | P0 | 主练：第3页 第3-4行 右手慢练（第56–59小节） |
| 40–50 min | P0 | 复习：昨天/上一周已学段落，保持手感 |
| 50–60 min | P1 | 总结：写完成记录 + 标注明日重点 |

时间不足时最低保留：至少把 第56–59小节 前 4 小节慢速弹顺；其余顺延。

---

## 📘教资 — plan_teach

📂 [打开源 PLAN.md](../../../plan/plan_teach/phase_01/week_07/day01_20261221/PLAN.md)

**Day01 · 2026-12-21 · Week07 · 学习动机（上）**

### 🎯 今日知识点

- **知识点1：学习动机的分类：内部 vs 外部；近景 vs 远景**：内部动机源于对学习本身的兴趣需要，外部动机源于外部奖惩评价。材料分析题常要求判断某学生动机类型并给出培养内部动机的建议。
- **知识点2：耶克斯-多德森定律**：学习动机强度与效率呈倒U型：动机过弱过强都降低效率，中等强度最佳；任务难度越大最佳动机水平越低。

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

