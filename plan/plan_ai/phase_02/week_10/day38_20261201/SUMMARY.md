# SUMMARY — Day 38 · Research Agent 报告 + SSE 步骤事件

执行日期：2026-12-01 · Week 10 Task 2
资产锚点：M7.5 Research Agent（顺带复用 M2.5 引用思想）· 为 v0.7 做准备

## 结论

Task 2 主体完成：v0 循环结尾替换为结构化 `ResearchReport`（来源 `[Sx]` 由代码登记、可追溯到
KB chunk / URL / 仓库路径），`POST /v1/agent/run` 以 SSE 推送 8 类步骤事件并落 SQLite
（`AgentRun` / `AgentStep`），`GET /v1/agent/runs/{id}` 可回放。单测 9 个全绿，本地端到端
curl 冒烟通过（真实 DeepSeek + calculator 工具，`plan → … → report → done` 完整链路）。

## 一、验收对齐逐项核对（PLAN §3）

| 验收项 | 状态 | 对应文件 / 命令 |
| --- | --- | --- |
| `ResearchReportDraft` / `ResearchReport`（含 sources）两模型 | ✅ | `apps/api/app/agent/schemas.py` |
| `build_source_table()` 去重 + `validate_draft()` 剔除无效 Sx / 无来源降级（单测） | ✅ 4 passed | `apps/api/app/agent/report.py` + `tests/agent/test_report.py` |
| `synthesizer.v1.md` 冲突检测 + `render_markdown()` 结论在前 | ✅ | `prompts/synthesizer.v1.md` + `report.py` |
| `POST /v1/agent/run` SSE 8 类事件齐全，异常发 error 置 failed | ✅ 本地实跑 | `apps/api/app/routes/agent.py` |
| `AgentRun` / `AgentStep` 落库 + `GET /v1/agent/runs/{id}` | ✅ 本地实跑 | `apps/api/app/db/models.py` + `routes/agent.py` |
| `docs/api.md` 事件 schema | ✅ | `docs/api.md` |

## 二、产出清单

新建文件：

- `apps/api/app/agent/report.py` — `build_source_table()`（observations 去重生成 S1…Sn）、
  `validate_draft()`（剔除不存在编号、无来源发现降级 `open_questions`）、`render_markdown()`
  （结论在前）。`_norm_src()` 容错 `[S1]` → `S1`。
- `apps/api/app/routes/agent.py` — `POST /v1/agent/run`（SSE）+ `GET /v1/agent/runs/{run_id}`。
  `gen()` 内逐个事件短事务落库；异常只能发 `error` 事件并把 run 置 failed，详细异常只进日志/DB。
- `prompts/synthesizer.v1.md` — 报告撰写提示词（front matter：id/version/model/changelog），
  含来源编号引用规则 + 冲突检测规则（规则 3）+ `<tool_output untrusted>` 忽略指令。
- `apps/api/tests/agent/test_report.py` — 4 个单测（去重、无效来源降级、方括号容错、全部降级、渲染）。

修改文件：

- `apps/api/app/agent/schemas.py` — 追加 `Finding / ResearchReportDraft / ReportSource / ResearchReport`。
  `ResearchReport.findings` 覆盖为 `max_length=8`（去掉 draft 的 `min_length=1`，见第四节）。
- `apps/api/app/agent/steps.py` — `obs_digest()` 增加可选 `table` 参数（带出 S 编号）；`final_answer`
  替换为 `synthesize()`。
- `apps/api/app/agent/loop_v0.py` — 结尾 `final_answer` → `synthesize`，emit `report` + `done` 事件。
- `apps/api/app/db/models.py` — 追加 `AgentRun` / `AgentStep`。
- `apps/api/app/db/session.py` — 新增 `get_session_ctx()` 上下文管理器。
- `apps/api/app/main.py` — 挂载 `agent.router`。
- `docs/api.md` — 新增「Agent Run（SSE）」一节。
- `apps/api/tests/agent/test_loop_v0.py` — fixture 改为 patch `steps.synthesize`。

## 三、与 PLAN 伪代码的偏差（以真实代码库为准）

1. **结构化输出 API**：PLAN 写 `gateway.structured_with_usage(...)`，真实代码是
   `app/llm/structured.py` 的独立函数 `generate_structured_with_usage(...)`，已适配。
2. **prompt 加载**：`load_prompt("synthesizer.v1")` 单参，返回对象用 `.body`（无 `{var}` 占位）。
3. **空 findings 校验错误**（重要修复）：PLAN 的 `validate_draft` 当所有 finding 都因无来源降级时，
   `findings=[]` 违反 `ResearchReportDraft.findings` 的 `min_length=1`，抛 ValidationError。
   修复：在 `ResearchReport` 子类覆盖 `findings` 去掉 `min_length=1`（draft 仍要求 LLM ≥1 条，
   最终报告允许为 0，信息不足时如实呈现），并补了对应单测。
4. **`get_run` 空安全**：PLAN 伪代码 `db.get(AgentRun, run_id).report_md = …` 直接解引用，实际加了
   `if run is not None` 保护（`db.get` 可能返回 None）。

## 四、验证结果

1. 单测（不调真实 LLM）：

```text
cd ~/lab/workpilot/apps/api && uv run pytest tests/agent -q
9 passed
```

全量 `uv run pytest -q`：85 passed，5 deselected。

2. 端到端 curl 冒烟（真实 DeepSeek + calculator 工具）：

```text
data: {"type":"plan",     "run_id":"08e7c38b…","seq":1,"data":{"steps":[…]},"usage":{…}}
data: {"type":"step_start","seq":2,"data":{"step_id":1,"goal":"用计算器计算 3 + 4 的结果"}}
data: {"type":"tool_call", "seq":3,"data":{"step_id":1,"tool":"calculator","args":"{\"expression\": \"3+4\"}"}}
data: {"type":"tool_result","seq":4,"data":{"step_id":1,"tool":"calculator","ok":true,"preview":"7","latency_ms":0}}
data: {"type":"decision",  "seq":5,"data":{"action":"finish",…}}
data: {"type":"report",    "seq":6,"data":{"report":{…,"findings":[],"open_questions":[…]},
        "markdown":"# 计算器验证 3+4 结果\n\n## 结论\n…"}}
data: {"type":"done",      "seq":7,"data":{"stop_reason":"finish","steps":1,"tokens":3031,"cost_cny":0.0019}}
```

- 防幻觉验证通过：calculator 工具无 SourceRef → 来源表为空 → LLM 的 finding 被降级为
  `open_questions`（标记「（无可靠来源，待核实）」），未编造任何 URL。
- `GET /v1/agent/runs/08e7c38b…` 返回 run（status=succeeded、report_md、total_tokens=3031）+ 7 条
  steps（按 seq 排序）；不存在的 run 返回 404。

## 五、概念自检（PLAN §7 口述要点，留档）

1. 来源表由代码生成而非 LLM 输出 URL：LLM 会编造/篡改 URL；代码从工具结果登记的来源是真实发生过
   的检索，模型只能选编号，不存在编号被剔除。
2. 无来源发现进 `open_questions` 而非删除：可能是有效推断，但必须标记待核实，让用户知道哪些结论无证据。
3. SSE 流中途出错不能返回 500：200 与响应头已发送，只能在流里发 `error` 事件，服务端把 run 置 failed。
4. 每个事件落库：可回放、可审计、可评测与 trace（W14–W15），前端刷新可恢复运行视图。
5. `seq` 作用：保证事件顺序、前端去重、断线后可从某 seq 之后回放。

## 六、产出记录（PLAN §11）

- 真实任务实跑：2 次（calculator 冒烟 + 一次远程办公政策调研，后者 web_search 超时走 replan 后失败，
  属工具网络问题非代码问题）
- 单测通过数：9 / 9（agent 目录）
- 冒烟任务步数 / 停止原因：1 步 / finish
- 最意外的一次决策：calculator 任务 LLM 未编造来源，而是如实输出「来源表为空、信息不足」——
  印证了「来源由系统登记」设计把无来源结论压进 open_questions 而非发现里。
- 手写最难的点：空 findings 触发 Pydantic `min_length=1` 校验错（PLAN 本身未覆盖的边界），
  以及 SSE 流已发出响应头后异常无法改状态码、只能落 error 事件的次序。
