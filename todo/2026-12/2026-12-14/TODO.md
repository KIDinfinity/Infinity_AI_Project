# 2026-12-14 周一 · TODO

> 共 4 个 plan 有今日任务

## AI — plan_ai

📂 [打开源 PLAN.md](../../../plan/plan_ai/phase_02/week_12/day43_20261214/PLAN.md)

**Day 43 · 2026-12-14 · Week 12 Task 1：会话记忆 + 上下文压缩**

### 🎯 今天一件事

让 Agent 在同一个会话里「记得上一轮说了什么」：`thread_id` 绑定 conversation，状态里保存对话消息与摘要，支持「把上一份报告第二点展开」这类追问；历史过长时自动压缩成摘要。

不碰：跨会话长期记忆（Day44）、审批（Day45）、多用户 / workspace 隔离（W19）。

### ✅ 验收对齐

- [ ] `ResearchState` 新增 `messages: Annotated[list[AnyMessage], add_messages]`、`summary: str`
- [ ] `observations` / `errors` 改为可重置 reducer；`new_turn_input()` 每轮重置单次运行字段
- [ ] `synthesize` 节点把报告 Markdown 作为 `AIMessage` 追加到 messages
- [ ] `context.py`：`count_tokens()`（tiktoken `cl100k_base` 近似）+ `history_for_prompt()`；`summarize` 节点超阈值时压缩，保留最近 `KEEP_LAST=4` 条
- [ ] planner / synthesizer 提示词带「对话历史」；planner 提示词升级 v1.2（追问规则）
- [ ] API：`RunIn.conversation_id` 可选；`thread_id = conversation_id`；同会话有 running / waiting_approval 运行时返回 409；响应头 `X-Conversation-Id`
- [ ] 3 个测试全绿；curl 追问演示成功；已 push

### ⏱ 时间块

| 时间        | 优先级 | 内容                                                        |
| ----------- | ------ | ----------------------------------------------------------- |
| 0–25 min    | P0     | state 改造 + `new_turn_input()` + synthesize 追加 AIMessage |
| 25–50 min   | P0     | `context.py` + `summarize` 节点 + `summarizer.v1.md`        |
| 50–65 min   | P0     | steps 注入历史 + planner v1.2                               |
| 65–85 min   | P0     | API conversation_id / 409 / 响应头                          |
| 85–105 min  | P0     | `test_conversation.py`                                      |
| 105–115 min | P1     | curl 追问演示；前端保存 conversationId +「新会话」按钮      |
| 115–120 min | P0     | 提交                                                        |

时间不足时最低保留：messages + thread 绑定 + 追问演示 + 追问测试（压缩只写测试，不演示）。

---

## 🎸吉他 — plan_guitar_rumbling

📂 [打开源 PLAN.md](../../../plan/plan_guitar_rumbling/phase_01/week_03/day11_2026-12-14/PLAN.md)

**Day 11 · 2026-12-14 · Week 03 · Solo A m7-8 慢速**

### 🎯 今天一件事

聚焦「Solo A m7-8 慢速」：练 第 7-8 小节，达成下面的验收勾选项。

不碰：强力和弦节奏、闷音、提速（Phase 3）。

### ✅ 验收对齐

- [ ] 当日小节每个音按准、节奏对，慢速（60bpm）不断不错

### ⏱ 时间块

| 时间 | 优先级 | 内容 |
| --- | --- | --- |
| 0–5 min | P0 | 热身：手腕/手指放松 + 空弦慢拨 |
| 5–40 min | P0 | 主练：Solo A m7-8 慢速（第 7-8 小节） |
| 40–50 min | P0 | 复习：前一天/上一段已学内容，保持手感 |
| 50–60 min | P1 | 总结：写完成记录 + 标注明日重点 |

时间不足时最低保留：当日小节 60bpm 连续弹 3 遍无错。

---

## 🎹钢琴 — plan_piano

📂 [打开源 PLAN.md](../../../plan/plan_piano/phase_01/week_03/day11_20261214/PLAN.md)

**Day 11 · 2026-12-09 · Week 02 · 第1页全页右手串联**

### 🎯 今天一件事

聚焦「第1页全页右手串联」：练 第25–31小节，达成下面的验收勾选项。

不碰：左手伴奏、双手合奏（Phase 2 才碰）、提速（Phase 3 才碰）。

### ✅ 验收对齐

- [ ] 第25–31小节 右手慢速（50-60bpm）连续 3 遍无错音、无错拍
- [ ] 第25–31小节 指法已固定并用铅笔标注
- [ ] 第25–31小节 能默弹一遍（背谱）

### ⏱ 时间块

| 时间 | 优先级 | 内容 |
| --- | --- | --- |
| 0–5 min | P0 | 热身：Hanon 第1条或 C 大调音阶，60bpm |
| 5–40 min | P0 | 主练：第1页全页右手串联（第25–31小节） |
| 40–50 min | P0 | 复习：昨天/上一周已学段落，保持手感 |
| 50–60 min | P1 | 总结：写完成记录 + 标注明日重点 |

时间不足时最低保留：至少把 第25–31小节 前 4 小节用 50bpm 慢速弹顺 3 遍；剩余小节顺延到次日开头。

---

## 📘教资 — plan_teach

📂 [打开源 PLAN.md](../../../plan/plan_teach/phase_01/week_06/day01_20261214/PLAN.md)

**Day01 · 2026-12-14 · Week06 · 认知过程基础——感知觉与注意**

### 🎯 今日知识点

- **知识点1：感觉的种类与知觉的特性**：知觉四大特性：选择性（从背景中突出对象）、整体性（依经验整体把握）、理解性（用已有经验理解对象）、恒常性（知觉条件变化但印象相对不变）。常以生活实例匹配特性类型。
- **知识点2：注意的品质与无意 / 有意注意规律**：注意品质包括广度、稳定性、分配、转移；教学应利用无意注意规律组织教学（生动教具），利用有意注意规律培养自觉性（明确目的）。材料分析题常给'学生走神'案例，要求用注意规律分析并给教学建议。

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

