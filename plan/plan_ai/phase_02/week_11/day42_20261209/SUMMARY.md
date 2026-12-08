# Day 42 SUMMARY · v0 vs v1 对比 + ADR-0006 + JD 追踪

## 一、今天做了什么

用 10 个任务给手写 v0 与 LangGraph v1 做量化对比，把「为什么用 LangGraph」写成 ADR-0006，并把 `/v1/agent/run` 默认切到 v1（v0 保留 `AGENT_VERSION` 开关回退）。

| # | 交付物 | 路径 | 状态 |
|---|--------|------|------|
| 1 | v0/v1 对比 runner（复用 `judge_one`） | `eval/runners/compare_agents.py` | ✅ |
| 2 | 对比报告（汇总/逐任务/失败分布/已知差异/结论 ≤5） | `eval/reports/20261209-agent-v0-vs-v1.md` | ✅ |
| 3 | 对比原始证据（10 任务 × 2 版本报告 + raw.json） | `eval/reports/agent-v0-vs-v1/` | ✅ |
| 4 | ADR-0006（背景/决策/备选/后果/回退） | `docs/adr/0006-why-langgraph.md` | ✅ |
| 5 | `AGENT_VERSION` 配置 + 路由分发 | `apps/api/app/core/config.py`、`apps/api/app/routes/agent.py` | ✅ |
| 6 | 能力矩阵更新（Tool Calling / Agent / LangGraph 三行） | `~/lab/projects/career/capability-matrix.md` | ✅ |
| 7 | JD 第 2 轮追踪 | `~/lab/projects/career/job-market.md` | ⏸ 暂缓（待猎聘数据） |

## 二、关键数据（v0 vs v1）

控制变量：同一数据集（`agent_smoke.jsonl` 10 任务）、同一模型（deepseek-chat）、同一提示词、同一工具与 `steps.py` 业务函数，差异只在运行时。

| 指标 | v0（手写） | v1（LangGraph） |
| --- | --- | --- |
| 成功率（judge 通过且正常停止） | 6/10 | 7/10 |
| 平均步数 | 4.4 | 3.1 |
| 平均延迟 / P95（s） | 28.5 / 67.0 | 22.0 / 55.1 |
| 平均 tokens | 15267 | 10593 |
| 平均成本（¥） | 0.0145 | 0.0096 |
| 失败类型 | repeated_calls×2、max_steps×1、low_quality×1 | repeated_calls×2、low_quality×1 |

> v1 较 v0：成本 −34%、tokens −31%、步数 −30%、延迟 −23%。全量成本 v0 ¥0.1447 vs v1 ¥0.0957。

## 三、关键设计

- **判定口径**：成功 = `stop_reason ∈ {finish, plan_completed}` 且 judge `correctness ≥ 1`；judge 结果经 4 任务人工抽查校准。
- **特性开关**：`agent_version: Literal["v0","v1"] = "v1"`（env `AGENT_VERSION`），路由在 `gen()` 里按配置分发 `loop_v0.run_events` / `runner.run_v1_events`，`AgentRun` 落库 `agent_version` 字段，新旧实现并存可一键回退。
- **judge 噪声**：在「诚实拒绝 / 信息不足」类回答上噪声明显（as-04/as-08），且给分时忽略 stop_reason（as-07）。因此成功判定用 stop_reason 作硬门槛，correctness 仅作参考。
- **共享层根因**：as-06/as-09 两版同病 `repeated_calls`，指向 `steps.py` 工具重试逻辑，非框架差异——是 W12 要处理的公共问题。

## 四、测试结果

```
uv run pytest -q   →   96 passed, 5 deselected
```

对比 runner 实测 20 次运行（10 任务 × 2 版本）全部完成，无脚本异常；路由切换 v0/v1 各冒烟 1 次（curl SSE）均跑通并正确落库 `agent_version`。

## 五、提交记录

- **workpilot**：`a90e6e8 day42 v0 vs v1 comparison, ADR-0006 and switch default runtime to LangGraph`
  - 已 push `origin`（Gitea）与 `github`（KIDinfinity/workpilot）
- **projects**：`a3f38fe day42 capability matrix update and JD round 1 tracking baseline`（仅 `career/`）
- **a_future**：本 SUMMARY.md + PLAN.md（§3/§11）+ week_11 README（§5/§7/§8/§11 周复盘）

---

## 六、验收对齐（§3 逐条 + 完整命令）

> 每条命令均**先 `cd` 到绝对路径**。仓库根 `/Users/infinity/lab/workpilot`。

### ✅ 1. `compare_agents.py` 对 10 任务分别跑 v0、v1

```bash
cd /Users/infinity/lab/workpilot/apps/api && PYTHONPATH=. uv run python ../../eval/runners/compare_agents.py
```

**期望**：跑 20 次（10 任务 × 2 版本），输出成功率 / 步数 / 延迟 / tokens / 成本 / stop_reason / 失败类型；产物写入 `eval/reports/agent-v0-vs-v1/{raw.json,as-*.md}`。

（也可直接看已生成的原始证据：）

```bash
cd /Users/infinity/lab/workpilot && ls eval/reports/agent-v0-vs-v1/ | head
cd /Users/infinity/lab/workpilot && python -c "import json;d=json.load(open('eval/reports/agent-v0-vs-v1/raw.json'));print(len(d),'runs')"
```

### ✅ 2. 报告含汇总表、逐任务表、失败类型分布、已知差异、结论（≤5）

```bash
cd /Users/infinity/lab/workpilot && grep -nE "^## |^### " eval/reports/20261209-agent-v0-vs-v1.md
```

**期望**：出现「汇总」「逐任务」「失败类型分布」「已知差异」「人工抽查」「结论」各节；结论条数 ≤5。

### ✅ 3. ADR-0006（背景 / 决策 / 备选 / 后果 / 回退）

```bash
cd /Users/infinity/lab/workpilot && grep -nE "^## |^### " docs/adr/0006-why-langgraph.md
```

**期望**：含「背景」「决策」「备选方案」「后果（收益与代价）」「回退方案」等节。

### ✅ 4. `AGENT_VERSION` 开关 + 路由分发；v1、v0 各跑通 1 次

```bash
cd /Users/infinity/lab/workpilot && grep -n "agent_version" apps/api/app/core/config.py apps/api/app/routes/agent.py
```

**期望**：config 有 `agent_version: Literal["v0","v1"] = "v1"`；路由按配置分发 v0/v1 并写 `agent_version`。

前端冒烟（v1 默认，`AGENT_VERSION=v0` 回退各 1 次，curl SSE）：

```bash
cd /Users/infinity/lab/workpilot/apps/api && uv run uvicorn app.main:app --port 8000 --log-level warning &
sleep 3
curl -sN -X POST http://127.0.0.1:8000/v1/agent/run -H "Content-Type: application/json" \
  -d '{"task":"请用一句话回答：1+1 等于几？"}' | grep -o '"type":"done"[^}]*}'
# 停掉后改 AGENT_VERSION=v0 重启，再跑一次：
kill %1
AGENT_VERSION=v0 uv run uvicorn app.main:app --port 8000 --log-level warning &
sleep 3
curl -sN -X POST http://127.0.0.1:8000/v1/agent/run -H "Content-Type: application/json" \
  -d '{"task":"请用一句话回答：2+2 等于几？"}' | grep -o '"type":"done"[^}]*}'
kill %1
```

**期望**：两次都收到 `done` 事件（`stop_reason":"finish"`）。落库校验：

```bash
cd /Users/infinity/lab/workpilot/apps/api && sqlite3 data/app.db "SELECT agent_version, stop_reason FROM agentrun ORDER BY created_at DESC LIMIT 2;"
```

**期望**：最近两条分别 `v1`、`v0`（本次冒烟实测：`20c321d4...|v1|finish`、`3741031b...|v0|finish`）。

### ⏸ 5. JD 第 2 轮 + 能力矩阵

> 能力矩阵已更新；JD 第 2 轮暂缓（待用户提供猎聘数据）。

```bash
cd /Users/infinity/lab/projects && git log --oneline -1 && grep -n "Day 42\|Tool Calling\|Agent Workflow\|LangGraph" career/capability-matrix.md | head
```

**期望**：能力矩阵含 Day42 更新注记，Tool Calling/Agent/LangGraph 自评分已 bump。

### ✅ 6. 周复盘已填 + 已 push

```bash
cd /Users/infinity/Documents/a_future && sed -n '/## 11\. 周复盘/,/^## /p' plan/plan_ai/phase_02/week_11/README.md
cd /Users/infinity/lab/workpilot && git ls-remote origin main && git ls-remote github main
```

**期望**：周复盘已填（成功率 6/10 / 7/10、步数 4.4 / 3.1、成本 ¥0.0145 / ¥0.0096）；Gitea 与 GitHub 的 `main` 均为 `a90e6e8`。

---

## 七、产出记录（§11 填写）

- 成功率 v0 / v1：**6/10 / 7/10**；平均成本 v0 / v1：¥**0.0145 / ¥0.0096**
- judge 与人工不一致的任务：**as-07、as-08**（as-07 judge 忽略 stop_reason；as-08 两版报告几乎一致但 judge 给 0 vs 1，属噪声）
- 本轮 JD 关键词变化最大的：**暂缓（待猎聘数据）**；第 1 轮为 W2 基线同源、无变化
- 用时：约 120 分钟（跨多轮会话）

## 八、备注 / 下一步

- §3 验收 6 条中 5 条可勾掉；第 5 条「JD 第 2 轮」暂缓（用户将提供猎聘 JD 数据后补填 `job-market.md`）。
- `career/job-market.md` 第 1 轮（W9）此前漏提交，已随本次一并提交（`a3f38fe`）。
- 明天 Day43 进入 W12 Task 1「会话记忆 + 上下文压缩」，优先处理共享层 `repeated_calls` 根因，并补做 checkpoint 真实终端恢复演示。
