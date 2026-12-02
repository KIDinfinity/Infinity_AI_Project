# 2026-12-16 周三 · TODO

> 共 4 个 plan 有今日任务

## AI — plan_ai

📂 [打开源 PLAN.md](../../../plan/plan_ai/phase_02/week_12/day45_20261216/PLAN.md)

**Day 45 · 2026-12-16 · Week 12 Task 3：HITL 审批 + SP-B 试点 + 简历更新（v0.8）**

### 🎯 今天一件事

给 Agent 加第一个写工具 `gitea_issue_create`，并保证它**只有在人批准后才会执行**：图在写工具前 `interrupt()` 暂停，`POST /v1/agent/runs/{id}/approve` 用 `Command(resume=...)` 继续；用测试证明未批准时 Gitea 写接口调用次数为 0，再用 SP-B 迷你流程（需求 → 任务拆解 → 审批 → 建 Issue）跑通主场景。打 tag `v0.8.0`。

不碰：除 `gitea_issue_create` 外的任何写工具、自动审批规则、MCP（W13）、公司 Gitea / Jira。

### ✅ 验收对齐

- [ ] `registry.execute(name, args, *, approved=False)`：非 read 工具未审批直接返回 `approval_required`（单测）
- [ ] `gitea_issue_create`：permission=write，仓库固定为 `GITEA_SANDBOX_REPO`（不接受模型传入 repo），使用 `GITEA_WRITE_TOKEN`
- [ ] `hitl.approve_node` 在写工具前 `interrupt()`；路由 act →（write）approve →（批准）tools /（拒绝）decide
- [ ] SSE 新事件 `approval_required`；AgentRun 置 `waiting_approval` + `pending_action`
- [ ] `POST /v1/agent/runs/{id}/approve {decision, edited_args}`：状态校验（非 waiting_approval 返回 409）、审计记录、`Command(resume=...)` 续跑并继续推 SSE
- [ ] `test_hitl.py`：中断时 0 次、拒绝后 0 次、批准后 1 次、修改参数后请求体为修改值
- [ ] 前端 `ApprovalCard`（P1）；SP-B 迷你流程建 ≥2 个 Issue（P1）；简历更新（P1）
- [ ] tag `v0.8.0` 推送；周复盘

### ⏱ 时间块

| 时间        | 优先级 | 内容                                             |
| ----------- | ------ | ------------------------------------------------ |
| 0–10 min    | P0     | Gitea bot / 沙盒仓库 / 写 token                  |
| 10–25 min   | P0     | `execute(approved)` 门禁 + `gitea_issue_create`  |
| 25–45 min   | P0     | `hitl.py` + 图路由 + runner 处理 `__interrupt__` |
| 45–60 min   | P0     | approve API + `docs/api.md`                      |
| 60–80 min   | P0     | `test_hitl.py`（今天最重要的产出）               |
| 80–85 min   | P0     | tag `v0.8.0` + push                              |
| 85–100 min  | P1     | `ApprovalCard` + hook `decide()`                 |
| 100–112 min | P1     | SP-B 迷你流程 + CLI                              |
| 112–120 min | P1     | 简历更新 + 周复盘                                |

时间不足时最低保留：门禁 + 写工具 + approve 节点 + API + 断言测试 + tag；审批卡片与 SP-B 顺延到 Day46 前 30 分钟（在 draft.md 记录）。

---

## 🎸吉他 — plan_guitar_rumbling

📂 [打开源 PLAN.md](../../../plan/plan_guitar_rumbling/phase_01/week_03/day13_2026-12-16/PLAN.md)

**Day 13 · 2026-12-16 · Week 03 · Solo A m11-12 慢速**

### 🎯 今天一件事

聚焦「Solo A m11-12 慢速」：练 第 11-12 小节，达成下面的验收勾选项。

不碰：强力和弦节奏、闷音、提速（Phase 3）。

### ✅ 验收对齐

- [ ] 当日小节每个音按准、节奏对，慢速（60bpm）不断不错

### ⏱ 时间块

| 时间 | 优先级 | 内容 |
| --- | --- | --- |
| 0–5 min | P0 | 热身：手腕/手指放松 + 空弦慢拨 |
| 5–40 min | P0 | 主练：Solo A m11-12 慢速（第 11-12 小节） |
| 40–50 min | P0 | 复习：前一天/上一段已学内容，保持手感 |
| 50–60 min | P1 | 总结：写完成记录 + 标注明日重点 |

时间不足时最低保留：当日小节 60bpm 连续弹 3 遍无错。

---

## 🎹钢琴 — plan_piano

📂 [打开源 PLAN.md](../../../plan/plan_piano/phase_01/week_03/day13_20261216/PLAN.md)

**Day 13 · 2026-12-11 · Week 02 · 第2页 第3-4行 右手慢练**

### 🎯 今天一件事

聚焦「第2页 第3-4行 右手慢练」：练 第36–43小节，达成下面的验收勾选项。

不碰：左手伴奏、双手合奏（Phase 2 才碰）、提速（Phase 3 才碰）。

### ✅ 验收对齐

- [ ] 第36–43小节 右手慢速（50-60bpm）连续 3 遍无错音、无错拍
- [ ] 第36–43小节 指法已固定并用铅笔标注
- [ ] 第36–43小节 能默弹一遍（背谱）

### ⏱ 时间块

| 时间 | 优先级 | 内容 |
| --- | --- | --- |
| 0–5 min | P0 | 热身：Hanon 第1条或 C 大调音阶，60bpm |
| 5–40 min | P0 | 主练：第2页 第3-4行 右手慢练（第36–43小节） |
| 40–50 min | P0 | 复习：昨天/上一周已学段落，保持手感 |
| 50–60 min | P1 | 总结：写完成记录 + 标注明日重点 |

时间不足时最低保留：至少把 第36–43小节 前 4 小节用 50bpm 慢速弹顺 3 遍；剩余小节顺延到次日开头。

---

## 📘教资 — plan_teach

📂 [打开源 PLAN.md](../../../plan/plan_teach/phase_01/week_06/day03_20261216/PLAN.md)

**Day03 · 2026-12-16 · Week06 · 学习概述**

### 🎯 今日知识点

- **知识点1：学习的分类：加涅学习结果分类、奥苏贝尔学习分类**：加涅分言语信息/智慧技能/认知策略/动作技能/态度五类；奥苏贝尔分接受学习vs发现学习、机械学习vs意义学习。
- **知识点2：中学生学习的特点**：以系统学习间接经验为主、有教师科学指导、具一定被动性、学习内容方法日益专门化系统化。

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

