# SUMMARY — Day 39 · Agent 时间线 UI + 简历 v0（v0.7）

执行日期：2026-12-02 · Week 10 Task 3
资产锚点：M4.3 Agent 运行视图、M13.3 简历 ×3 · 版本里程碑 **v0.7**（Research Agent v0，手写循环）

## 结论

Task 3 完成：`/agent` 页面落地——输入任务 → SSE 竖向时间线实时展示（规划 / 工具调用 / 结果 / 决策），
每条显示耗时与 tokens/成本，结束后展示 sanitize 后的 Markdown 报告与可点击来源。10 任务冒烟
**10/10 可用**，留下 v0 基线（`eval/reports/20261202-agent-v0-smoke.md`，供 W11 LangGraph 迁移
v0/v1 对比复用）；三版简历骨架建好；打 tag `v0.7.0` 并推送 Gitea + GitHub。

## 一、验收对齐逐项核对（PLAN §3）

| 验收项 | 状态 | 对应文件 / 命令 |
| --- | --- | --- |
| `readSSE()` 抽出通用解析，`useStreamingAnswer` 复用 | ✅ | `apps/web/src/lib/sse.ts`（Day38 已存在，已确认复用） |
| `useAgentRun` hook：start/stop、events、status、汇总 tokens+成本 | ✅ | `apps/web/src/hooks/useAgentRun.ts` |
| 时间线按事件类型分图标/标题；tool_call+tool_result 合并；参数/结果可折叠；显示耗时与 tokens/成本 | ✅ | `apps/web/src/components/agent/{AgentTimeline,TimelineItem}.tsx` |
| 工具结果 `<pre>` 纯文本；报告 react-markdown + rehype-sanitize；来源 URL 可点击 `rel="noopener noreferrer"` | ✅ | `apps/web/src/components/agent/ReportView.tsx` |
| `eval/datasets/agent_smoke.jsonl` 10 任务 + 冒烟报告 | ✅ | `eval/datasets/agent_smoke.jsonl` + `eval/reports/20261202-agent-v0-smoke.md` |
| `career/resume/` 三份简历骨架，每份 ≥3 bullet | ✅ | `~/lab/projects/career/resume/resume-{frontend,ai-fullstack,ai-engineer}.md` |
| tag `v0.7.0` 推送 Gitea + GitHub | ✅ | tag `v0.7.0` → commit `40469b3` |

## 二、产出清单

新建（workpilot）：

- `apps/web/src/api/agent.ts` — `AgentEventType` / `AgentEvent` / `AgentUsage` / `ReportSource` / `ResearchReport` 类型
- `apps/web/src/hooks/useAgentRun.ts` — `useAgentRun`（start/stop/events/status/totals，消费 `readSSE(res.body)`）
- `apps/web/src/components/agent/AgentTimeline.tsx` — 事件归并 `toEntries()` + 时间线
- `apps/web/src/components/agent/TimelineItem.tsx` — PLAN/TOOL/DECIDE/ERR 徽标 + `<details>` 折叠参数/结果
- `apps/web/src/components/agent/ReportView.tsx` — react-markdown + rehype-sanitize + 来源列表
- `apps/web/src/pages/AgentPage.tsx` — textarea + run/stop + 汇总 + 时间线 + 报告
- `eval/datasets/agent_smoke.jsonl` — 10 任务（3 KB / 2 Web+KB / 2 Gitea 仓库 / 2 Gitea Issue / 1 信息不足）
- `eval/runners/run_agent_smoke.py` — in-process 消费 `run_events()` 的冒烟 runner
- `eval/reports/20261202-agent-v0-smoke.md` + `eval/reports/agent-v0-smoke/as-01..10.md` — 冒烟基线

修改（workpilot）：

- `apps/web/src/App.tsx` — 新增 Agent nav 链接 + `/agent` 路由

新建（career，`~/lab/projects`）：

- `career/resume/resume-frontend.md` / `resume-ai-fullstack.md` / `resume-ai-engineer.md` — 三版简历骨架

## 三、验证结果

### 1. 前端构建（tsc + vite build）

```bash
cd ~/lab/workpilot/apps/web && pnpm build
# ✓ built in 248ms（290 modules，tsc -b 通过，无类型错误）
```

### 2. 本地 SSE 端到端（真实 DeepSeek + calculator 工具，无鉴权）

```bash
curl -N -s -X POST http://localhost:8000/v1/agent/run \
  -H "Content-Type: application/json" \
  -d '{"task": "用计算器算 3 + 4 的结果"}'
# data: {"type":"plan", ...}
# data: {"type":"step_start", ...}
# data: {"type":"tool_call", "data":{"step_id":1,"tool":"calculator","args":"{\"expression\": \"3+4\"}"}}
# data: {"type":"tool_result", ...}
# data: {"type":"decision", "data":{"action":"finish", ...}}
# data: {"type":"report", "data":{"report":{...}, "markdown":"# ..."}}
# data: {"type":"done", "data":{"stop_reason":"finish","steps":1,"tokens":...,"cost_cny":...}}
```

回放（用上面流里第一个事件里的 `run_id`）：

```bash
curl -s http://localhost:8000/v1/agent/runs/<run_id>
# {"run": {...status=succeeded...}, "steps": [...]}
```

### 3. 生产环境（公网 IP `8.148.216.61`，HTTP + basic_auth，无 TLS/域名）

> 部署入口为 Caddy：`/v1/*` → `api:8000`（`flush_interval -1`，SSE 不缓冲）；其余路径 → 静态 SPA（`/agent` 由 `try_files … /index.html` 兜底）。basic_auth 用户名 `infinity`，密码见 `.env.prod` 的 `BASIC_AUTH_HASH`（bcrypt，明文密码自行保管）。下例 `<PASSWORD>` 处替换为真实密码。

健康检查（公网，带鉴权）：

```bash
curl -s -u infinity:<PASSWORD> http://8.148.216.61/health
# {"status":"ok"}  （或类似健康响应）
```

SSE 冒烟（公网，带鉴权）：

```bash
curl -N -s -u infinity:<PASSWORD> -X POST http://8.148.216.61/v1/agent/run \
  -H "Content-Type: application/json" \
  -d '{"task": "用计算器算 3 + 4 的结果"}'
# 期望：连续 data: 行，plan → ... → report → done，末尾 {"type":"done", ...}
```

回放（公网）：

```bash
curl -s -u infinity:<PASSWORD> http://8.148.216.61/v1/agent/runs/<run_id>
```

前端 `/agent` 页面（公网，SPA 返回 index.html）：

```bash
curl -s -u infinity:<PASSWORD> http://8.148.216.61/agent | head -20
# 期望：返回 index.html（含 <div id="root">），非 404
```

无鉴权访问应被拦截（basic_auth 生效验证）：

```bash
curl -sI http://8.148.216.61 | head -1
# 期望：HTTP/1.1 401
```

### 4. 冒烟基线（可复跑）

```bash
cd ~/lab/workpilot/apps/api && PYTHONPATH=. uv run python ../../eval/runners/run_agent_smoke.py 20261202
```

本次结果（10/10 可用）：

| id | stop_reason | steps | tokens | cost(¥) | 耗时s | 工具序列 | 人工判定 |
|---|---|---|---|---|---|---|---|
| as-01 | finish | 3 | 11083 | 0.0101 | 12.9 | kb_search,gitea_repo_read,kb_search | Y |
| as-02 | plan_completed | 4 | 13827 | 0.0141 | 36.9 | kb_search,web_search,http_fetch | Y |
| as-03 | finish | 4 | 13894 | 0.0146 | 37.6 | kb_search,web_search,http_fetch | Y |
| as-04 | finish | 4 | 13745 | 0.0145 | 36.6 | web_search,http_fetch,kb_search | Y |
| as-05 | plan_completed | 4 | 14019 | 0.0126 | 32.8 | kb_search,web_search,http_fetch,http_fetch | Y |
| as-06 | repeated_calls | 4 | 13138 | 0.0112 | 12.9 | gitea_repo_read ×4 | Y（重复调用） |
| as-07 | finish | 3 | 10277 | 0.0114 | 11.8 | gitea_repo_read ×2 | Y |
| as-08 | finish | 1 | 3503 | 0.0035 | 5.3 | gitea_issue_read | Y（无数据诚实拒答） |
| as-09 | finish | 1 | 3319 | 0.0029 | 4.4 | gitea_issue_read | Y（无数据诚实拒答） |
| as-10 | plan_completed | 6 | 19255 | 0.0193 | 67.8 | kb_search,web_search,web_search | Y（正确拒答） |

汇总：成功 10/10，平均步数 3.4，平均 tokens 11606，平均耗时 25.9s，总成本 ¥0.1142。

## 四、与 PLAN 伪代码的偏差（以真实代码库为准）

1. **`readSSE()` 签名**：PLAN 写 `readSSE(res: Response)`，真实 `apps/web/src/lib/sse.ts` 的
   `readSSE()` 接收 `ReadableStream<Uint8Array>`（即 `res.body`），且产出 `{event, data}` 的
   `SSEMessage`（后端无 `event:` 行，event 恒为 "message"）。`useAgentRun` 用
   `for await (const {data} of readSSE(res.body))` 适配。
2. **代理前缀**：PLAN 假设 `/api`，真实 Vite 代理前缀是 `/v1`（`/v1 → http://127.0.0.1:8000`），
   fetch URL 为 `/v1/agent/run`。
3. **事件 schema**：以 `loop_v0.py` 为准（非 `docs/api.md`）——`done.data` 无 `usage` 字段，
   顶层 `usage: {tokens, cost_cny}` 为 float；`tool_result.data` 为 `{ok, error, preview, latency_ms}`。
4. **Gitea 白名单**：`GITEA_READ_REPOS=["infinity/workpilot"]`（非 PLAN 示例的 "sandbox-issues"），
   冒烟 as-08/as-09 改回 `infinity/workpilot`。
5. **`entry.seq` 不存在**：时间线归并后 `TimelineEntry` 无 `seq` 字段，React key 改用数组下标 `i`。

## 五、观察与后续（冒烟暴露的问题，非阻断）

1. **as-06 `repeated_calls`**：读 README 时 `gitea_repo_read` 重复调用 4 次触发终止。结论正确但存在
   重复调用浪费 → W11 在 loop 中记录「同 tool+同 args 已调用次数」，超阈值拒绝并提示换参数。
2. **as-02/05/10 `plan_completed`**：部分任务以 `plan_completed` 收尾（报告仍产出）。需确认这是
   合法路径还是缺一次显式 finish。
3. **as-03/04 抓取不完整**：`http_fetch` 抓到导航页而非正文时，Agent 诚实标「待确认/信息不足」而非
   编造——符合预期。
4. **as-10 拒答**：股价预测正确拒答（信息不足 + 未指明公司），未编造结论。

## 六、产出记录（PLAN §11）

- 冒烟：成功 10/10，平均步数 3.4，平均 tokens 11606，平均耗时 25.9s，总成本 ¥0.1142
- 主要失败类型：无硬失败（as-06 `repeated_calls` 重复调用终止；as-08/09 gitea 无 issue 数据诚实拒答）
- 演示 GIF 路径：（未录制，P1 项时间不足保留，Day40 前可补）
- v0.7.0 commit：`40469b3`（workpilot，`feat(web): agent timeline page with streaming events and report view`）
- 简历 commit：`c1856cf`（projects，`docs(career): resume v0 skeletons x3`）
- 用时：约 100 分钟（含冒烟等待）

## 七、部署说明（给验收/后续操作）

- 公网入口：`http://8.148.216.61`（HTTP，无 TLS/域名；443 关闭）
- 鉴权：Caddy `basic_auth`（用户 `infinity`，bcrypt hash 在 `.env.prod` 的 `BASIC_AUTH_HASH`）
- SSE 已配置 `flush_interval -1`，Caddy 不缓冲事件流
- 部署命令：`make deploy`（`DEPLOY_HOST` 默认 `wp-prod`）
- GitHub `main` 分支与本地存在非 fast-forward 分歧（github 为 v0.5 快照 `9bca160`）：
  v0.7.0 tag 已推送 GitHub 成功；`git push github main` 被拒，需按「公开快照」流程单独更新
  （发布前做敏感信息检查），本次未 force-push。
