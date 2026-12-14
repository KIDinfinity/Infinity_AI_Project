# Day 45 执行总结（SUMMARY）

> 对应 PLAN：[PLAN.md](./PLAN.md)
> 项目：WorkPilot（DA-01）· 主题：Human-in-the-loop（HITL）写工具审批 + SP-B 试点流程
> 完成日期：2026-12-16

---

## 一、概述

本日按 PLAN 完成 HITL（人工审批）能力落地，核心目标：**写工具（gitea_issue_create）在获得人工批准前绝不执行**，并打通「SP-B 需求拆解 → 人工审批 → 自动创建 Issue」试点流程。共完成 Step 1–7：

| Step | 内容 | 结果 |
|------|------|------|
| 1 | 执行门控（execute gate）：写工具需 `approved=True` | ✅ 通过测试 |
| 2 | 新增 `gitea_issue_create` 写工具（permission=write，repo 固定到 sandbox） | ✅ 完成 |
| 3 | `hitl.approve_node`：graph `interrupt()` 暂停等待人工决定 | ✅ 完成 |
| 4 | runner/API 续跑：`Command(resume=...)` + `/approve` 端点 + 审计落库 | ✅ 完成 |
| 5 | 前端 `ApprovalCard`（SSE 审批事件 → 按钮卡片） | ✅ 完成（tsc 通过） |
| 6 | SP-B 试点流程（breakdown → review 中断 → create） | ✅ 完成（import/compile 验证） |
| 7 | 简历更新 + 提交 + 打 tag `v0.8.0` + 推送到 origin/github | ✅ 完成 |

**双层防御**：graph 层 `interrupt()`（审批节点）+ 执行层 `execute(approved=False)`（注册表门控），任一层缺失都不会执行写操作。

---

## 二、验收对齐（逐条）

> 说明：本地命令为**权威验证**（pytest / python / git / tsc），可直接在任何目录运行（命令内已 `cd` 到绝对路径）。涉及运行中服务的项，同时给出公网 `http://8.148.216.61` 的 curl（`-u infinity:123456`），并标注 `make deploy` 前置（当前生产服务器仍运行 v0.8.0 之前代码，尚未部署 HITL 审批端点）。

### 验收项 1：执行门控——写工具未批准即拒绝

```bash
cd /Users/infinity/lab/workpilot/apps/api && uv run pytest tests/agent/test_hitl.py::test_execute_gate -q
# 预期：1 passed（execute 不带 approved=True 调用写工具 → 返回 error="approval_required"）
```

### 验收项 2：`gitea_issue_create` 的权限与仓库固定

```bash
cd /Users/infinity/lab/workpilot/apps/api && uv run python -c "from app.tools.registry import get_tool; from app.core.config import settings; t=get_tool('gitea_issue_create'); print('permission=', t.permission, '| args_model=', t.args_model.__name__, '| sandbox_repo=', settings.gitea_sandbox_repo)"
# 预期：permission= write | args_model= IssueCreateArgs | sandbox_repo= <owner/repo>
```

### 验收项 3：审批节点中断 + 路由（中断后停在 `approve`，批准才进入 create）

```bash
cd /Users/infinity/lab/workpilot/apps/api && uv run pytest tests/agent/test_hitl.py::test_no_write_until_approved -q
# 预期：1 passed（断言 next == ("approve",)，且中断 0 次、拒绝 0 次均未执行写工具）
```

### 验收项 4：SSE `approval_required` 事件 + `waiting_approval` 状态

本地（先启动服务）：

```bash
cd /Users/infinity/lab/workpilot && make dev   # 后台热重载，监听 :8000
# 另开终端，触发一次会调用写工具的运行（SP-B 试点脚本可确定性触发中断）：
cd /Users/infinity/lab/workpilot/apps/api && uv run python ../../scripts/sp_b_pilot.py
# 预期：SSE 输出 approval_required 事件（含 kind/tool/step_id/goal/args/run_id），并停在「全部批准? [y/N]」等待输入
```

公网（前置：`cd /Users/infinity/lab/workpilot && make deploy` 部署 v0.8.0）：

```bash
curl -sS -u infinity:123456 -N -X POST http://8.148.216.61/v1/agent/run \
  -H 'Content-Type: application/json' \
  -d '{"task":"在沙箱仓库创建一个标题为「导出报告为 Markdown」的 issue"}'
# 预期：SSE 流中出现 data: {"type":"approval_required","data":{"kind":"issue_batch_approval",...}}
```

### 验收项 5：`/approve` 端点校验（404 / 409 / 422）

公网（前置 `make deploy`）：

```bash
# 422：edit 但缺 edited_args（校验在 run 查询之前，任意 run_id 均命中）
curl -sS -u infinity:123456 -o /dev/null -w '%{http_code}\n' \
  -X POST http://8.148.216.61/v1/agent/runs/whatever/approve \
  -H 'Content-Type: application/json' -d '{"decision":"edit"}'
# 预期：422

# 404：不存在的 run_id
curl -sS -u infinity:123456 -o /dev/null -w '%{http_code}\n' \
  -X POST http://8.148.216.61/v1/agent/runs/nonexistent/approve \
  -H 'Content-Type: application/json' -d '{"decision":"approve"}'
# 预期：404（响应体含 "run not found"）

# 409：对非 waiting_approval 的已存在 run 调用（防重复/越序审批）
curl -sS -u infinity:123456 -o /dev/null -w '%{http_code}\n' \
  -X POST http://8.148.216.61/v1/agent/runs/<已完成run_id>/approve \
  -H 'Content-Type: application/json' -d '{"decision":"approve"}'
# 预期：409（响应体含 "run status is ..."）

# 200（SSE 续跑）：对 waiting_approval 的 run 批准并继续
curl -sS -u infinity:123456 -N \
  -X POST http://8.148.216.61/v1/agent/runs/<waiting_approval的run_id>/approve \
  -H 'Content-Type: application/json' -d '{"decision":"approve"}'
# 预期：返回 text/event-stream，继续吐出后续事件直至 done
```

### 验收项 6：HITL 测试 4 个用例全绿

```bash
cd /Users/infinity/lab/workpilot/apps/api && uv run pytest tests/agent/test_hitl.py -q
# 预期：4 passed（test_no_write_until_approved / test_write_once_after_approve_with_edit / test_execute_gate / test_unknown_decision_is_reject）
```

### 验收项 7：前端 ApprovalCard（tsc）+ SP-B 试点 + 简历

```bash
# 前端类型检查
cd /Users/infinity/lab/workpilot/apps/web && npx tsc -b
# 预期：exit 0

# SP-B 试点脚本（读取样例需求 → 拆解 → 中断 → 批准 → 建 Issue）
cd /Users/infinity/lab/workpilot/apps/api && uv run python ../../scripts/sp_b_pilot.py

# 简历已更新（W12）
cd /Users/infinity/lab/projects && git --no-pager log -1 --oneline
# 预期：31cdd5e docs(career): biweekly resume update (W12)
```

### 验收项 8：打 tag `v0.8.0` 并推送

```bash
cd /Users/infinity/lab/workpilot && git tag -l | grep v0.8.0 && git --no-pager log -1 --oneline
# 预期：v0.8.0  /  9430fa7 feat(agent): human-in-the-loop approval for write tools and SP-B pilot flow
```

---

## 三、产出记录

### 测试 / 校验结果

| 校验项 | 命令 | 结果 |
|--------|------|------|
| 全量 API 测试 | `cd apps/api && uv run pytest -q` | **113 passed, 5 deselected** |
| HITL 专测 | `uv run pytest tests/agent/test_hitl.py -q` | 4 passed |
| 前端类型检查 | `cd apps/web && npx tsc -b` | exit 0 |
| SP-B graph 编译 | `import app.scenarios.sp_b_req_breakdown.graph` | CompiledStateGraph ✅ |

### 新增文件

- `apps/api/app/scenarios/__init__.py`
- `apps/api/app/scenarios/sp_b_req_breakdown/__init__.py`
- `apps/api/app/scenarios/sp_b_req_breakdown/graph.py`（SP-B：breakdown → review 中断 → create）
- `scripts/sp_b_pilot.py`（CLI 试点）
- `data/sample/sp_b_requirement.md`（脱敏样例需求）

### 修改文件

- `apps/api/app/tools/registry.py`（execute gate + ToolResult + Tool + get_tool）
- `apps/api/app/tools/builtin/gitea.py`（gitea_issue_create + IssueCreateArgs）
- `apps/api/app/llm/schemas.py`（TaskBreakdown / TaskItem）
- `apps/api/app/agent/hitl.py`（approve_node）
- `apps/api/app/routes/agent.py`（/runs/{id}/approve + gen 复用 + AgentStep 审计）
- `apps/api/tests/agent/test_hitl.py`（4 个用例）
- `apps/web/...`（ApprovalCard 前端）
- `.env.example`（补 GITEA_WRITE_TOKEN / GITEA_SANDBOX_REPO）
- `~/lab/projects/career/resume/resume-{ai-engineer,ai-fullstack,frontend}.md`（W12 简历更新）

### 提交 / 标签 / 推送

| 仓库 | 提交 / 标签 | 推送 |
|------|-------------|------|
| workpilot | `9430fa7 feat(agent): human-in-the-loop approval for write tools and SP-B pilot flow`；tag `v0.8.0` | origin（localhost:3000）+ github（main + tag）✅ |
| projects | `31cdd5e docs(career): biweekly resume update (W12)` | origin ✅ |
| a_future | 本 SUMMARY.md | 当前分支 `feature/init` ✅ |

### 关键设计

- **双层防御**：graph `interrupt()`（审批节点）+ `execute(approved=False)` 执行门控。
- **审批审计**：`AgentRun.pending_action`（waiting_approval）+ `AgentStep(type="approval")` 落库，记录谁在何时做了什么决定。
- **gitea_issue_create**：`permission="write"`，args `IssueCreateArgs{title(4–120), body(≤4000)}`，repo 固定 `settings.gitea_sandbox_repo`，token 走 `settings.gitea_write_token`。
- **SP-B 图**：`breakdown`（结构化生成 TaskBreakdown → drafts）→ `review`（interrupt 带 drafts；approve/reject/edit）→ `create`（循环 `execute("gitea_issue_create", approved=True)`）→ END；`route_after_review` 决定 create 或 END。

### 未完成 / 待办（如实说明）

- **生产部署**：公网 `8.148.216.61` 的 `/approve` 端点相关验收需先 `make deploy`（当前服务器仍是 v0.8.0 之前的代码，`/v1/agent/runs/{id}/approve` 返回通用 "Not Found"）。
- **SP-B 运行时验证**：脚本 import/compile 已验证；完整跑通需配置 LLM key + gitea 写 token（`.env`）。
- **前端运行时验证**：ApprovalCard 类型检查通过，未做浏览器端到端手测。
