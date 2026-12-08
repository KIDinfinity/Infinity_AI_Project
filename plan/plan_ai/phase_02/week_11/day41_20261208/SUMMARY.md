# Day 41 SUMMARY · Agent 可靠性（重试 / 降级 / 断点续跑）

## 一、今天做了什么

给 WorkPilot 的 LangGraph Agent 加上「扛得住」的三层可靠性：Gateway 多 provider 自动降级、节点级 RetryPolicy、SQLite checkpointer 断点续跑，并用故障注入测试覆盖每一类故障的处理路径。

| # | 交付物 | 路径 | 状态 |
|---|--------|------|------|
| 1 | 重试分层表（每层职责/次数） | `docs/agent-reliability.md` | ✅ |
| 2 | Gateway 多 provider 降级 + `LLMUnavailable` | `apps/api/app/llm/gateway.py` | ✅ |
| 3 | fallback/checkpoint 配置字段 | `apps/api/app/core/config.py`、`.env.example` | ✅ |
| 4 | 节点 `RetryPolicy` + `is_transient` | `apps/api/app/agent/graph.py` | ✅ |
| 5 | 工具错误观察化 + decider 提示词 v1.1 | `apps/api/app/agent/nodes.py`、`prompts/decider.v1.1.md` | ✅ |
| 6 | `AsyncSqliteSaver` 接入 lifespan | `apps/api/app/main.py` | ✅ |
| 7 | `run_v1_events` 支持 resume + CLI `--resume` | `apps/api/app/agent/runner.py`、`scripts/agent_v1.py` | ✅ |
| 8 | 降级测试（3）+ 故障测试（3）+ checkpoint 测试（1） | `tests/llm/test_fallback.py`、`tests/agent/test_faults.py`、`tests/agent/test_checkpoint.py` | ✅ |

## 二、关键设计

- **重试只有一个主人**：六层各司其职——SDK 关闭（`max_retries=0`）、Gateway 单 provider 指数退避（2 次）、Gateway 多 provider 降级（1 次切换）、节点 RetryPolicy（`max_attempts=2`）、工具不重试（错误转 `ok=False` 观察）、全部失败抛 `LLMUnavailable` 快速失败。
- **降级 ≠ 重试**：`_retryable()` 只对「对方的问题」（超时 / 连接 / 429 / 5xx）降级；400 / 401 是「我们的问题」，走 `_raise_normalized` 立即抛出，不降级。全失败抛 `LLMUnavailable`（`AppError`，503）。
- **Provider 抽象**：`Provider` dataclass（name/base_url/api_key/model/timeout/client），`__post_init__` 里 `AsyncOpenAI(max_retries=0)`；`_create()` 返回 `(resp, attempts, ms, provider)` 四元组，日志与成本记录带 provider 名。
- **`is_transient` 排除 `LLMUnavailable`**：`LLMUnavailable` 代表所有 provider 已穷尽，节点 RetryPolicy 不再重试；`ValueError`（含 Pydantic `ValidationError`，结构化输出校验失败）、`TimeoutError`、`ConnectionError` 才重试。`tools` 节点**不**加重试（错误已在 `execute()` 转 `ok=False`）。
- **checkpointer**：`AsyncSqliteSaver.from_conn_string()` 接受**纯路径**（如 `data/checkpoints.sqlite`）或 `:memory:`，**不接受** `sqlite:///` 前缀；`thread_id = run_id`。`run_v1_events` 用 `_SENTINEL` 区分「首次调用」（构造 `initial_state(task)`）与「resume」（`input_state=None` 从 checkpoint 续跑），保持旧调用方向后兼容。
- **respx 不可用（本次最大卡点）**：openai **3.x** SDK 内部用 `httpx2`（独立 fork，非 `httpx`），respx 默认 patcher 只能接管 `httpx`，请求会穿透到真实 API。改沿用 `test_llm_gateway.py` 的「注入假客户端」模式，给 `LLMGateway` 增加 `fallback_client=` 注入参数。

## 三、依赖版本

- `langgraph` **1.2.25**、`langgraph-checkpoint-sqlite` **3.1.3**、`aiosqlite` **0.22.1**
- `openai` **3.24.0**（用 `httpx2`，导致 respx 失效）、`tenacity` **9.1.4**

## 四、测试结果

```
uv run pytest -q   →   96 passed, 5 deselected
```

新增测试 7 个全绿：

| 文件 | 用例 | 验证 |
|------|------|------|
| `tests/llm/test_fallback.py` | `test_fallback_on_500` | 主 provider 5xx → 切 fallback，`provider == "fallback"` |
| | `test_auth_error_does_not_fallback` | 401 → 抛 `llm_auth_failed`，fallback 不调用 |
| | `test_all_down_raises` | 主 + fallback 全失败 → 抛 `LLMUnavailable` |
| `tests/agent/test_faults.py` | `test_tool_timeout_graceful` | 工具超时转 `ok=False`，run 走到 report/done |
| | `test_node_retry_once` | `ValueError` 被 RetryPolicy 重试 1 次后成功 |
| | `test_llm_unavailable_fails_fast` | `LLMUnavailable` 不重试，快速抛出 |
| `tests/agent/test_checkpoint.py` | （1 个） | `interrupt_before=["decide"]` → resume → 产出 report |

> 真实 CLI 演练（Step 6）与 `--resume` 演示（§3 第 6 条）为 P1、依赖真实 LLM key，本次未执行；resume 逻辑已由 `test_checkpoint.py` 覆盖。

## 五、提交记录

- **workpilot**：`a6e70fc feat(agent): node retry policy, provider fallback and sqlite checkpointer with resume`（17 文件 +615/−70）
  - 已 push `origin`（Gitea）与 `github`（KIDinfinity/workpilot）
- **a_future**：本 SUMMARY.md（本次提交）

---

## 六、验收对齐（§3 逐条 + 完整命令）

> 每条命令均**先 `cd` 到绝对路径**。仓库根 `/Users/infinity/lab/workpilot`。

### ✅ 1. `docs/` 中写出「重试分层表」

```bash
cd /Users/infinity/lab/workpilot && sed -n '1,60p' docs/agent-reliability.md
```

**期望**：出现 6 层（SDK / Gateway 单 provider / Gateway 多 provider / 节点 / 工具 / 全部失败），每层带「处理的错误 / 策略 / 次数」。

### ✅ 2. Gateway fallback：配置化 + 降级规则 + `LLMUnavailable` + provider 日志

```bash
cd /Users/infinity/lab/workpilot && grep -n "llm_fallback_base_url\|llm_fallback_model\|llm_fallback_api_key\|checkpoint_db" apps/api/app/core/config.py
cd /Users/infinity/lab/workpilot && grep -n "_retryable\|class LLMUnavailable\|llm_fallback_used\|max_retries=0\|raise LLMUnavailable" apps/api/app/llm/gateway.py
```

**期望**：config 有 3 个 fallback 字段 + `checkpoint_db`；gateway 有 `_retryable`（超时/连接/429/5xx 才降级）、`LLMUnavailable`、`max_retries=0`、降级日志 `llm_fallback_used`。

### ✅ 3. OpenAI SDK `max_retries=0`

```bash
cd /Users/infinity/lab/workpilot && grep -n "max_retries=0" apps/api/app/llm/gateway.py
```

**期望**：`Provider.__post_init__` 中 `AsyncOpenAI(..., max_retries=0)`。

### ✅ 4. 节点 `retry_policy=RetryPolicy(...)`，`retry_on` 排除 `LLMUnavailable`

```bash
cd /Users/infinity/lab/workpilot && grep -n "def is_transient\|LLMUnavailable\|RetryPolicy\|retry_policy" apps/api/app/agent/graph.py
```

**期望**：`is_transient` 首行 `if isinstance(exc, LLMUnavailable): return False`；`plan/act/decide/synthesize` 4 个节点带 `retry_policy=LLM_RETRY`，`tools` 节点不带。

### ✅ 5. `AsyncSqliteSaver` 在 lifespan 创建；`thread_id = run_id`

```bash
cd /Users/infinity/lab/workpilot && grep -n "AsyncSqliteSaver\|build_graph(checkpointer" apps/api/app/main.py
cd /Users/infinity/lab/workpilot && grep -n "thread_id" apps/api/app/agent/runner.py
```

**期望**：lifespan 里 `AsyncSqliteSaver.from_conn_string(settings.checkpoint_db)` → `build_graph(checkpointer=saver)`；runner 里 `configurable` 含 `thread_id: run_id`。

### ✅ 6. `--resume` 演示

> 逻辑已由 `test_checkpoint.py` 覆盖；真实 CLI 演示需真实 LLM key，本次未执行（P1）。

```bash
cd /Users/infinity/lab/workpilot/apps/api && uv run pytest tests/agent/test_checkpoint.py -v
```

**期望**：`1 passed`（`interrupt_before=["decide"]` → 断言 `snap.next == ("decide",)` → 新 graph 同 db `ainvoke(None, config)` → 最终 state 有 report）。

### ✅ 7. 故障注入测试 3 + checkpoint 1 全绿；已 push

```bash
cd /Users/infinity/lab/workpilot/apps/api && uv run pytest tests/llm/test_fallback.py tests/agent/test_faults.py tests/agent/test_checkpoint.py -q
```

**期望**：`7 passed`。确认已 push：

```bash
cd /Users/infinity/lab/workpilot && git log --oneline -1 && git ls-remote origin main && git ls-remote github main
```

**期望**：本地、Gitea（origin）、GitHub（github）三个 `main` 的 commit hash 一致（`a6e70fc`）。

---

## 七、产出记录（§11 填写）

- 备用 provider：**未配置**（DashScope / Ollama 可选），真实演练结果：**未执行（P1，需真实环境）**
- `--resume` 演示：中断前 step_count / 恢复后 next / 最终 stop_reason：**未执行真实 CLI 演示**（逻辑由 `test_checkpoint.py` 覆盖）
- 测试通过数：**96 passed, 5 deselected**（新增 7 个全绿）
- 卡点：respx 无法拦截 openai 3.x 的 `httpx2` 传输层 → 改用注入假客户端（`fallback_client=` 参数）；`test_faults.py` 模块级注册 `_slow_test` 污染全局 `_REGISTRY` → 改 fixture 注册 + 清理
- 用时：约 100 分钟（跨多轮会话）

## 八、备注 / 下一步

- §3 验收 7 条中 6 条可勾掉；第 6 条「`--resume` 演示」因依赖真实 LLM key 未做终端演示（逻辑已测）。
- **API 路由 `routes/agent.py` 仍调用 `loop_v0.run_events`**：Day41 步骤清单未包含「切换路由」一项，按「只做一件事 + 不碰」原则未改动；checkpointer 目前主要服务 CLI 与测试。若要让线上真正用 LangGraph + 断点续跑，需把该路由换成 `run_v1_events`（可复用 Day40 已证明的等价性）。
- 明天 Day42：v0 vs v1 对比 + ADR + JD 追踪。
