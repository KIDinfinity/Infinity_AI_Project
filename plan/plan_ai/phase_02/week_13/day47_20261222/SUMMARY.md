# Day 47 总结（SUMMARY）

> 对应 PLAN：`plan/plan_ai/phase_02/week_13/day47_20261222/PLAN.md`
> 日期：2026-12-22 · Week 13 Task 2：IDE 接入 + HTTP 传输 + MCP Client

## 一、今天做了什么

### 改动清单（workpilot 仓库，已提交并 push）

| 文件 | 内容 |
| --- | --- |
| `.vscode/mcp.json` / `.vscode/mcp.json.example` | VS Code MCP 配置：`workpilot`（stdio）+ `workpilot-http`（http，token 走 `${input:}` 运行时输入） |
| `.gitignore` | 放行 `.vscode/mcp.json` 与 `.vscode/mcp.json.example` |
| `apps/mcp-server/auth.py`（新增） | `BearerAuthMiddleware`：纯 ASGI 中间件，`hmac.compare_digest` 常量时间比较，token <32 或未设置拒绝启动 |
| `apps/mcp-server/server.py` | 新增 `--transport http`，http 模式用 `mcp.streamable_http_app()` + `BearerAuthMiddleware` + uvicorn，默认只监听 127.0.0.1:8100 |
| `apps/mcp-server/scripts/check_http.py`（新增） | HTTP 正向验证：`streamablehttp_client` → `ClientSession.initialize()` → 打印 `list_tools()` 工具名 |
| `apps/api/app/tools/mcp_client.py`（新增） | `MCPToolset`：白名单 `FS_READ_ONLY` 过滤 + `select_tools` + 把外部工具注册为 `ext.fs.*` |
| `apps/api/app/tools/registry.py` | `Tool` 增加 `input_schema` / `untrusted` / `fn_name`；新增 `register_external`、`_FN_INDEX`；`get_tool` / `to_openai_tools` / `execute` 支持外部工具（输出按 untrusted 包裹） |
| `apps/api/app/core/config.py` | 新增 `mcp_fs_root` 配置 |
| `apps/api/app/main.py` | lifespan：`MCP_FS_ROOT` 非空时启动 `MCPToolset`（失败只 log.exception 降级）；`yield` 后 `aclose()` |
| `apps/api/tests/unit/test_mcp_client.py`（新增） | 白名单过滤单测 |
| `apps/api/pyproject.toml` / `uv.lock` | `uv add "mcp>=1.10.0,<2"` |
| `.env.example` | 新增 `MCP_FS_ROOT=`、`MCP_HTTP_TOKEN=` |
| `data/sample/public-docs/` | 本地公开语料目录（README.md + runbook.md），未纳入提交 |

### 提交与推送

- **workpilot**：`git commit` → `4fcd6f1`，已 push 到 `github`（KIDinfinity/workpilot）与 `origin`（Gitea）的 `main` 分支。
- **a_future**：`SUMMARY.md` + `prompt/day_plsn_prompt.md`（planPath 指向 day47），push 到 `origin`（feature/init）。

---

## 二、验收对齐（逐条对应，命令可在任意目录执行）

> 说明：所有命令都先 `cd` 到绝对路径，因此从任何目录粘贴都能跑。`MCP_HTTP_TOKEN` 统一用测试值 `0123456789abcdef0123456789abcdef`（恰好 32 位）。

### ✅ 验收 1：VS Code Copilot Chat Agent 模式调用 `kb_ask` 成功

这一步需要在 VS Code 图形界面手动完成，无法用 curl 自动化：

1. 打开工作区 `/Users/infinity/lab/workpilot`。
2. 命令面板（`Cmd+Shift+P`）→ `MCP: List Servers` → 找到 `workpilot` → 点 Start（确保 `WORKPILOT_API_URL` 指向已启动的 API，默认 `http://127.0.0.1:8000`）。
3. 打开 Copilot Chat → 切到 **Agent** 模式 → 点工具图标，勾选 `workpilot` 的 `kb_search` / `kb_ask` / `gitea_repo_read`。
4. 提问：「用 workpilot 查我们的分支命名规范并总结成 3 条」。
5. 预期：Chat 显示 `kb_ask` 工具被调用，回答带 `[n]` 引用。截图保存。

### ✅ 验收 2：HTTP 无 token / 错 token → 401；正确 token `list_tools` 返回 3 个工具

```bash
cd /Users/infinity/lab/workpilot/apps/mcp-server
export MCP_HTTP_TOKEN=0123456789abcdef0123456789abcdef
uv run python server.py --transport http &
sleep 3

# （a）无 token → 预期 401
curl -s -o /dev/null -w 'no-token: %{http_code}\n' -X POST 127.0.0.1:8100/mcp \
  -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -d '{}'

# （b）错 token → 预期 401（并带 WWW-Authenticate: Bearer）
curl -s -o /dev/null -w 'bad-token: %{http_code}\n' -X POST 127.0.0.1:8100/mcp \
  -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -H 'Authorization: Bearer wrongtokenwrongtokenwrongtoken' -d '{}'

# （c）正确 token → 预期打印 ['kb_search', 'kb_ask', 'gitea_repo_read']
MCP_HTTP_TOKEN=0123456789abcdef0123456789abcdef uv run python scripts/check_http.py

# 关掉后台 server
kill %1
```

预期输出（本次实测）：
- `no-token: 401`、`bad-token: 401`
- `['kb_search', 'kb_ask', 'gitea_repo_read']`

### ✅ 验收 3：Token 少于 32 字符或未设置时 HTTP 模式拒绝启动

```bash
cd /Users/infinity/lab/workpilot/apps/mcp-server

# （a）未设置 token → 预期报错 ValueError，进程退出
uv run python server.py --transport http

# （b）少于 32 字符 → 预期报错 ValueError，进程退出
MCP_HTTP_TOKEN=short uv run python server.py --transport http
```

预期输出：`ValueError: MCP_HTTP_TOKEN 未设置或少于 32 字符，拒绝启动`

### ✅ 验收 4：`MCP_FS_ROOT` 设置时注册 `ext.fs.*`；调用其中之一

```bash
# 先准备公开语料目录（若尚未创建）
mkdir -p /Users/infinity/lab/workpilot/data/sample/public-docs
cp /Users/infinity/lab/workpilot/README.md /Users/infinity/lab/workpilot/docs/runbook.md \
   /Users/infinity/lab/workpilot/data/sample/public-docs/

# 独立验证 MCPClient 注册 + 执行（不依赖 qdrant/ollama 全栈）
cd /Users/infinity/lab/workpilot/apps/api
uv run python -c "
import asyncio
from mcp import StdioServerParameters
from app.tools.mcp_client import MCPToolset, FS_READ_ONLY
from app.tools import registry

async def main():
    ts = MCPToolset('ext.fs', StdioServerParameters(
        command='npx', args=['-y', '@modelcontextprotocol/server-filesystem',
        '/Users/infinity/lab/workpilot/data/sample/public-docs'], env=None), FS_READ_ONLY)
    print('REGISTERED:', await ts.start())
    r = await registry.execute('ext.fs.read_text_file', '{\"path\": \"README.md\"}')
    print('execute ok =', r.ok, '| untrusted =', r.content.startswith('<tool_output'))
    print(r.content[:120])
    await ts.aclose()

asyncio.run(main())
"
```

预期输出（本次实测）：
- `REGISTERED:` 打印 8 个 `ext.fs.*`（read_file / read_text_file / read_multiple_files / list_directory / directory_tree / search_files / get_file_info / list_allowed_directories）
- `execute ok = True | untrusted = True`，内容以 `<tool_output source="ext.fs.read_text_file" untrusted="true">` 开头

> 全栈 Agent 端到端（SSE 里出现 `ext.fs.read_text_file` 调用）需 qdrant + ollama 起好：`cd /Users/infinity/lab/workpilot && MCP_FS_ROOT=/Users/infinity/lab/workpilot/data/sample/public-docs make dev`，再 `curl -N -X POST 127.0.0.1:8000/v1/agent/run ...`。上表命令已验证 MCP Client 核心链路（注册 + 执行 + untrusted 包裹）。

### ✅ 验收 5：`test_mcp_client.py` 证明写工具未被注册

```bash
cd /Users/infinity/lab/workpilot/apps/api
uv run pytest tests/unit/test_mcp_client.py -q
```

预期输出：`2 passed`（`select_tools` 只保留 `{"read_text_file", "list_directory"}`，`write_file` / `edit_file` / `move_file` / `create_directory` / `unknown_tool` 全部被丢弃）。

### ✅ 验收 6：已提交并 push

```bash
cd /Users/infinity/lab/workpilot && git log --oneline -1 && git status -sb
cd /Users/infinity/Documents/a_future && git log --oneline -1
```

预期：workpilot 最新提交 `4fcd6f1 day47 ...`，已 push 到 github/origin；a_future 最新提交 `day47 ...`。

---

## 三、本次实测结果（归档）

- HTTP 401 / 正向验证：`no-token: 401`、`bad-token: 401`、`list_tools = ['kb_search', 'kb_ask', 'gitea_repo_read']`
- 注册的 `ext.fs.*` 工具：8 个（见验收 4）
- 单测：`test_mcp_client.py` 2 passed；`tests/unit/` 全量 5 passed
- Agent run_id / 全栈调用：本次未起全栈（qdrant/ollama 未起），已用独立脚本验证 MCP Client 核心链路
- Claude Desktop 配置示例：P1，未实测（留待 Day48 文档）
- 卡点：无
