# Day 40 SUMMARY · LangGraph 迁移

## 一、今天做了什么

把 WorkPilot 手写的 plan→act→tools→decide→synthesize 循环迁移为 LangGraph 状态图。节点内部**复用** `steps.py` 与自己的 M1 Gateway（不换 LangChain 模型类），产出与 v0 同构的 SSE 事件，并用「假 LLM 对齐测试」证明迁移零回归。

| # | 交付物 | 路径 | 状态 |
|---|--------|------|------|
| 1 | `ResearchState(TypedDict)` | `apps/api/app/agent/state.py` | ✅ |
| 2 | 5 个 async 节点 | `apps/api/app/agent/nodes.py` | ✅ |
| 3 | `build_graph()` + 3 条条件边 | `apps/api/app/agent/graph.py` | ✅ |
| 4 | Mermaid 流程图 | `docs/agent-graph.md` | ✅ |
| 5 | 事件映射 + 运行器 | `apps/api/app/agent/events.py`、`runner.py` | ✅ |
| 6 | CLI 入口 | `scripts/agent_v1.py` | ✅ |
| 7 | v0/v1 对齐测试 | `apps/api/tests/agent/test_parity.py` | ✅ |

## 二、关键设计

- **reducer**：`observations` / `errors` 用 `Annotated[list, operator.add]` 声明，节点只返回增量，框架自动累加。
- **判断与路由分离**：停止判断写在 `decide_node` 里，router `route_after_decide` 只读 `decision.action` 返回字符串键（continue→act / replan→plan / finish→synthesize），`synthesize → END`。
- **stream_mode="updates"**：每个节点完成后产出 `{node_name: update}`，正好一一映射为 SSE 事件。
- **recursion_limit=60**：默认 25 会因 8 步 × 3 节点超步抛 `GraphRecursionError`，显式调大；业务层停止条件（max_steps / token_budget / repeated_calls）仍先触发。
- **API 协议零改动**：v1 事件类型与 v0 完全一致，前端无需改。

## 三、依赖版本

- `langgraph` **1.2.25**
- `langgraph-checkpoint-sqlite` **3.1.3**（今天只装上，checkpointer 留 Day41）

## 四、测试结果

```
uv run pytest tests/agent -q   →   12 passed
uv run pytest -q               →   89 passed, 5 deselected
```

对齐测试 3 个场景（假 LLM）全部通过：

| 场景 | v0/v1 工具序列 | 停止原因 |
|------|----------------|----------|
| finish | 一致 | `finish` |
| plan_completed | 一致 | `plan_completed` |
| repeated_calls | 一致 | `repeated_calls` |

**真实任务验证**：`agent_v1.py "调研 LangGraph 的核心概念…"` 端到端跑通，事件类型序列为 `plan → step_start → tool_call → tool_result → decision → … → report → done`，与 v0 一致（网络搜索在沙箱内超时属环境问题，非代码 bug）。

**已知差异**（按 PLAN 写进 Day42 对比报告）：v1 在 decide 前做强制停止判断，达上限时少一次 decider LLM 调用，故对齐只比较工具序列与停止原因，不比较 token 数。

## 五、提交记录

- **workpilot**：`day40 migrate agent loop to LangGraph StateGraph with v0 parity tests`（10 文件 +1076/-3）
  - 已 push `origin`（Gitea）与 `github`（KIDinfinity/workpilot，强制推送覆盖原 public-release 快照，用户确认）
- **a_future**：见本次提交（`prompt/day_plsn_prompt.md` 路径 day39→day40 + 本 SUMMARY）

---

## 六、验收对齐（§3 逐条 + 完整命令）

> 每条命令均**先 `cd` 到绝对路径**，在任何目录下复制即可运行。仓库根 `/Users/infinity/lab/workpilot`。

### ✅ 1. `state.py`：`ResearchState(TypedDict)`，`observations`/`errors` 用 `Annotated[list, operator.add]`

```bash
cd /Users/infinity/lab/workpilot && grep -n "class ResearchState\|Annotated\[list, operator.add\]\|observations:\|errors:" apps/api/app/agent/state.py
```

**期望**：看到 `class ResearchState(TypedDict, total=False)`，以及 `observations: Annotated[list[dict], operator.add]` 和 `errors: Annotated[list[str], operator.add]`。

### ✅ 2. `nodes.py`：5 个节点均为 `async def`

```bash
cd /Users/infinity/lab/workpilot && grep -n "async def" apps/api/app/agent/nodes.py
```

**期望**：5 行 —— `plan_node` / `act_node` / `tools_node` / `decide_node` / `synthesize_node`，全部 `async def`。

### ✅ 3. `graph.py`：`build_graph()` 含 3 条条件边，`synthesize → END`

```bash
cd /Users/infinity/lab/workpilot && grep -n "add_node\|add_conditional_edges\|add_edge\|START\|END" apps/api/app/agent/graph.py
```

**期望**：5 个 `add_node`；`add_conditional_edges("decide", route_after_decide, {"continue": "act", "replan": "plan", "finish": "synthesize"})` 一行含 3 条条件边；`add_edge("synthesize", END)`。

### ✅ 4. `docs/agent-graph.md` 含 `draw_mermaid()` 输出

```bash
cd /Users/infinity/lab/workpilot && sed -n '1,25p' docs/agent-graph.md
```

**期望**：出现 ` ```mermaid ` 代码块，内含 `flowchart` 与 `plan → act → tools → decide` 等节点连线（由 `build_graph().get_graph().draw_mermaid()` 生成）。

### ✅ 5. `events.py` + `runner.run_v1_events()`：v1 与 v0 同类型事件，`recursion_limit` 已配置

先确认 recursion_limit：

```bash
cd /Users/infinity/lab/workpilot && grep -n "recursion_limit" apps/api/app/agent/runner.py
```

**期望**：`config = {"recursion_limit": 60, ...}`。

再跑一个真实任务看事件流（v1）：

```bash
cd /Users/infinity/lab/workpilot && env PYTHONPATH=apps/api uv run --project apps/api python scripts/agent_v1.py "调研 LangGraph 的核心概念，输出3个要点"
```

**期望**：按顺序打印 `plan → step_start → tool_call → tool_result → decision → … → report → done`，最后一行 `done` 带 `stop_reason` / `steps` / `tokens` / `cost_cny`。对比 v0：

```bash
cd /Users/infinity/lab/workpilot && env PYTHONPATH=apps/api uv run --project apps/api python scripts/agent_v0.py "调研 LangGraph 的核心概念，输出3个要点"
```

**期望**：两版事件**类型序列一致**（工具序列与停止原因的对齐由 §6 的 parity 测试严格保证）。

### ✅ 6. `test_parity.py` 3 个任务 v0/v1 工具序列与停止原因一致；已 push

```bash
cd /Users/infinity/lab/workpilot/apps/api && uv run pytest tests/agent/test_parity.py -v
```

**期望**：`3 passed`（`finish` / `plan_completed` / `repeated_calls`）。确认已 push：

```bash
cd /Users/infinity/lab/workpilot && git log --oneline -1 && git ls-remote origin main && git ls-remote github main
```

**期望**：本地、Gitea（origin）、GitHub（github）三个 `main` 的 commit hash 一致，均含 `day40` 提交。

---

## 七、产出记录（§11 填写）

- langgraph / langgraph-checkpoint-sqlite 版本：**1.2.25 / 3.1.3**
- 真实任务 v0 vs v1 事件类型序列是否一致：**一致**（v1 端到端跑通，事件类型与 v0 相同）
- 对齐测试通过数：**3 / 3**
- 卡点：pytest parametrize 不能用 async lambda（改用模块级 async 函数）；GitHub 远程 main 是无关历史，经确认后强制推送覆盖 public-release 快照
- 用时：约 90 分钟

## 八、备注 / 下一步

- 今天按 PLAN 步骤 1–6 全部完成，第 3 节验收 6 条全部可勾掉 → Task 1 DONE。
- **API 路由 `routes/agent.py` 仍调用 `loop_v0.run_events`**：Day 40 的步骤清单未包含「切换路由」一项（§8 强调协议零改动，v1 已证明等价）。若需让线上真正切到 LangGraph，只需把该路由里的 `loop_v0.run_events(...)` 换成 `run_v1_events(...)`（一行），建议 Day41 做 checkpointer 时一并切换。已按 PLAN「只做一件事 + 不碰」原则未擅自改动。
- 明天 Day41：RetryPolicy / fallback / checkpointer。
