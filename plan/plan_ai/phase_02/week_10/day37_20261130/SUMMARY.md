# SUMMARY — Day 37 · 手写 plan→act→observe 循环 v0

执行日期：2026-11-30 · Week 10 Task 1
资产锚点：M7.1（为 v0.7 做准备）

## 结论

Task 1 主体完成：`loop_v0.py` 手写循环 + 4 个停止条件 + 单测全绿 + 端到端冒烟通过。
**未提交**（按本次指示跳过「已 push」）；3 个任务的实跑因 Gitea/Qdrant 服务当前不可达
（正在迁移到 8.148.216.61）留作部署环境内执行，命令已列在下方。

## 一、验收对齐逐项核对（PLAN §3）

| 验收项 | 状态 | 对应文件 / 命令 |
| --- | --- | --- |
| schemas.py 六个模型 | ✅ | `apps/api/app/agent/schemas.py` |
| steps.py 四个纯异步函数 | ✅ | `apps/api/app/agent/steps.py` |
| loop_v0.run_events() 异步生成器 | ✅ | `apps/api/app/agent/loop_v0.py` |
| 4 停止条件 + max_replans=2 | ✅ | `loop_v0.py` 内 while 控制流 |
| 单测 4 个停止条件全绿（不调 LLM） | ✅ 4 passed | `apps/api/tests/agent/test_loop_v0.py` |
| CLI 跑 3 个任务 + trace | ⚠️ 冒烟通过，3 任务待服务 | `scripts/agent_v0.py`（见下文） |
| 已 push | ⏭️ 跳过 | 按指示不提交 |

## 二、产出清单

新建文件：

- `apps/api/app/agent/schemas.py` — `Plan / PlanStep / Decision / ToolCallReq / Observation /
  AgentEvent / AgentState`。`ToolCallReq.key()` 用「工具名 + 参数排序后 sha1」做重复调用指纹；
  可变默认值统一 `Field(default_factory=...)`。
- `apps/api/app/agent/steps.py` — `plan_step / choose_action / decide_step / final_answer` 四个无状态
  async 函数 + `tool_catalog()` / `obs_digest()` 辅助 + 进程级 `gateway` 单例。
- `apps/api/app/agent/loop_v0.py` — `run_events()` 异步生成器，逐个 yield `AgentEvent`。
- `prompts/planner.v1.md` / `prompts/decider.v1.md` — 版本化提示词（front matter：id/version/model/changelog）。
- `scripts/agent_v0.py` — CLI，打印 `seq + type + data` 完整 trace。
- `apps/api/tests/agent/test_loop_v0.py` — 4 个停止条件单测（monkeypatch steps.*，不调真实 LLM）。
- `docs/adr/draft.md` — Step1 理由（三句）。

修改文件：

- `apps/api/app/llm/structured.py` — 新增 `generate_structured_with_usage()`，返回 `(obj, {"tokens","cost_cny"})`，
  不改原 `generate_structured()`（避免影响 `/v1/extract`）。

## 三、与 PLAN 伪代码的偏差（以真实代码库为准）

PLAN 伪代码里 `gateway.structured_with_usage()`、`load_prompt("planner","v1")`、`from app.prompts import
load_prompt` 在实际代码库中并不存在，已按真实 API 适配：

- 结构化输出是 `app/llm/structured.py` 的**独立函数** `generate_structured()`，而非 gateway 方法 → 新增变体
  `generate_structured_with_usage()`。
- prompt 加载是 `load_prompt("planner.v1")`（`id.vN` 单参），返回带 `.render(**values)` / `.body` 的 Prompt 对象；
  front matter 需 `id` / `version`(数值) / `model` / `changelog`(列表)，而非 PLAN 的 `name` / `version: v1`。
- `gateway.chat_with_tools()` 返回 `ToolChatResult`（`.message` / `.total_tokens` / `.cost_cny`），
  `gateway.chat()` 返回 `ChatResult`（`.content` / `.usage.total_tokens` / `.cost`）。
- CLI 用 `PYTHONPATH=apps/api uv run --project apps/api python scripts/agent_v0.py`（沿用 tool_demo.py 的
  导入方式），而非 PLAN 的 `cd apps/api && uv run python ../../scripts/agent_v0.py`（后者因 `sys.path[0]`
  指向脚本目录而 import 不到 `app.*`）。

## 四、验证结果

1. 单测（不调真实 LLM）：

```text
4 passed, 1 warning in 1.41s
```

2. 端到端冒烟（真实 DeepSeek + calculator 工具）：

```text
 1 plan        {"steps": [{"id": 1, "goal": "计算 123 乘以 456 再加上 789 的结果", "suggested_tool": "calculator"}]}
 2 step_start  {"step_id": 1, "goal": "计算 123 乘以 456 再加上 789 的结果"}
 3 tool_call   {"step_id": 1, "tool": "calculator", "args": "{\"expression\": \"123*456+789\"}"}
 4 tool_result {"step_id": 1, "tool": "calculator", "ok": true, "error": null, "preview": "56877", "latency_ms": 0}
 5 decision    {"action": "finish", "reason": "计算器已返回结果 56877，与 123×456+789 一致，信息足以回答任务。"}
 6 done        {"stop_reason": "finish", "final": "…123 × 456 + 789 = 56,877…", ...}
```

结果正确（123×456+789 = 56877），五类事件完整，停止原因 `finish`。

## 五、3 个任务（待 Gitea / Qdrant 服务恢复后执行）

当前 `GITEA_BASE_URL=http://localhost:3000`、`QDRANT_URL=http://localhost:6333` 均不可达（curl 返回 000），
与「迁移到 8.148.216.61」的上下文一致。服务恢复后，在部署环境执行：

```bash
cd ~/lab/workpilot
PYTHONPATH=apps/api uv run --project apps/api python scripts/agent_v0.py "我们知识库里的 RAG 分块策略是什么？和 Qdrant 官方推荐的 hybrid search 做法相比有什么可改进之处？"
PYTHONPATH=apps/api uv run --project apps/api python scripts/agent_v0.py "阅读 workpilot 仓库的 README 和 deploy 目录，总结部署步骤，并列出缺失的文档"
PYTHONPATH=apps/api uv run --project apps/api python scripts/agent_v0.py "sandbox-issues 仓库有哪些 open issue？按主题归类，每个按 3 小时估算总工作量"
```

> 任务 1 依赖 `kb_search`（Qdrant 需有已入库的团队知识库）；任务 2/3 依赖 `gitea_repo_read` /
> `gitea_issue_read`（Gitea 需在线，且 `GITEA_READ_REPOS` 覆盖目标仓库）。

## 六、概念自检（PLAN §7 口述要点，留档）

1. 三类 LLM 调用：规划（结构化 Plan）、每步选工具（function calling）、每步决策（结构化 Decision），
   最后一次汇总（普通 chat）。
2. `Decision.action` 用 `Literal`：控制流必须可枚举、可校验，自由文本需再解析、易错不可测。
3. 4 个停止条件：finish=正常结束；max_steps=死循环/漫游；token 预算=成本失控；重复检测=模型卡在同一调用。
4. replan 设上限：防「计划→失败→再计划」无限打转，超限退化为顺序执行直至停止。
5. steps 无状态纯函数：可单测、可被 LangGraph 节点直接包装复用。
6. 手写最大工程缺陷：状态只在内存、进程挂了就丢；不能中断等人工审批；流程不可视化——W11–W12 要解决的。

## 七、产出记录（PLAN §11）

- 3 个任务实跑：**未执行**（服务不可达，见第五节）
- 单测通过数：**4 / 4**
- 冒烟任务步数 / 停止原因：**1 步 / finish**
- 最意外的一次决策：无（冒烟任务单步即 finish，符合预期）
- 手写最难的点：`loop_v0` 通过 `steps.plan_step` 模块属性调用（保证 monkeypatch 生效）与
  `usage` 在「工具调用拦截 / 正常执行」两条分支间的正确透传（拦截时不重复计费）。
