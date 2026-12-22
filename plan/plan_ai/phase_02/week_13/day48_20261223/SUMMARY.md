# Day 48 执行总结（SUMMARY）

- 日期：2026-12-23 · Week 13 Task 3
- 执行对象：`plan/plan_ai/phase_02/week_13/day48_20261223/PLAN.md`
- 目标：MCP Demo + 文档 + JD 追踪，发布 v0.9.0

---

## 一、本次完成了什么

| Step | 产出 | 状态 |
| --- | --- | --- |
| Step 2 | `workpilot/docs/mcp.md`（MCP 集成指南：工具清单 + 3 种 Host 配置 + HTTP 模式 + 安全说明 7 条 + 排障） | ✅ 已提交 |
| Step 2 | `workpilot/docs/adr/0007-mcp-adapter.md`（MCP Server 作为 HTTP 适配层的决策） | ✅ 已提交 |
| Step 2 | `workpilot/README.md` 增加「MCP（IDE 集成）」小节 + 补全 ADR 索引（0006/0007） | ✅ 已提交 |
| Step 2 | `workpilot/docs/adr/README.md` 索引补 0006/0007 | ✅ 已提交 |
| Step 3 | `career/job-market.md` 第 3 轮（MCP 专项回查，见下方「缺口说明」） | ✅ 已提交 |
| Step 4 | `career/interview-questions.md` +5 道 MCP 面试题（Q11–Q15） | ✅ 已提交 |
| Step 5 | `workpilot/CHANGELOG.md`（v0.9.0）、gitleaks 无告警、tag `v0.9.0`、推送 Gitea + GitHub | ✅ 已推送 |
| Step 6 | `week_13/README.md` 第 7 节 PASS/FAIL + 第 11 节周复盘 | ✅ 已提交 |

提交信息：
- workpilot：`3365d01` `day48 MCP docs + ADR 0007 + changelog v0.9.0`（tag `v0.9.0`）
- projects：`bf97e0d` `docs(career): JD round 3 and 5 MCP interview questions`
- a_future：`feature/init` 分支（本 SUMMARY + week_13 README）

---

## 二、缺口说明（诚实记录）

1. **录屏（Step 1）未产出**：需人工在 VS Code Copilot Chat Agent 模式操作 + macOS 录屏（`Cmd+Shift+5`），脚本执行环境无法完成。建议 Day49 或下次真实使用时补录到 `~/lab/workpilot-media/mcp-demo-v0.9.mov`。
2. **JD 第 3 轮未采集全新 JD**：无可用公开检索工具，猎聘/Boss 直聘需登录。为不编造数据，改为对既有 10 条 JD 做 MCP 专项回查（逐条判定 RAG / Agent / MCP / Eval / Observability 是否显式出现）。结论：MCP 是「伴随加分项」而非独立必备（3/10 条，且全与 Tool Calling 同现）；Eval/Observability 更稀缺，P2 叙事应把评测排在 MCP 之前。
3. **第 2 轮（W11）JD 追踪历史缺口**：`job-market.md` 中第 2 轮从未记录，已在第 3 轮结论中标注，建议后续补 5 条真实新 JD。

---

## 三、验收验证命令（curl，可复制执行）

> 前置：WorkPilot API 已启动（`cd ~/lab/workpilot && docker compose up -d`，监听 `127.0.0.1:8000`）。
> 公网部署地址为 `8.148.216.61`（HTTP，无 TLS），如需走公网把 `127.0.0.1:8000` 换成 `8.148.216.61`（Caddy 已加 basic auth，需附 `-u user:pass`）。

### 1. 知识库检索 `kb_search`（对应 MCP 工具 kb_search）

```bash
curl -s -X POST http://127.0.0.1:8000/v1/kb/search \
  -H "Content-Type: application/json" \
  -d '{"query":"分支规范","top_k":5}'
# 期望：返回带 score/source 的片段列表
```

### 2. 知识库问答 `kb_ask`（对应 MCP 工具 kb_ask）

```bash
curl -s -X POST http://127.0.0.1:8000/v1/kb/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"我们的分支规范是什么？","top_k":5}'
# 期望：返回带引用编号 [n] 的答案 + citations
```

### 3. 工具调用 `gitea_repo_read`（对应 MCP 工具 gitea_repo_read）

```bash
curl -s -X POST http://127.0.0.1:8000/v1/tools/invoke \
  -H "Content-Type: application/json" \
  -d '{"name":"gitea_repo_read","args":{"owner":"KIDinfinity","repo":"workpilot","path":"README.md"}}'
# 期望：返回 README.md 文本
```

### 4. write 工具被拒（安全校验：MCP 只暴露 read）

```bash
curl -s -o /dev/null -w "%{http_code}\n" -X POST http://127.0.0.1:8000/v1/tools/invoke \
  -H "Content-Type: application/json" \
  -d '{"name":"gitea_issue_create","args":{"owner":"KIDinfinity","repo":"workpilot","title":"x"}}'
# 期望：403（write 工具不在 MCP_EXPOSED 白名单 / permission != read）
```

### 5. 文档列表

```bash
curl -s http://127.0.0.1:8000/v1/kb/docs
# 期望：返回已入库文档 id/title 列表
```

### 6. MCP HTTP 模式 —— 无 token 被拒（401）

```bash
cd ~/lab/workpilot/apps/mcp-server
# 先启动（另开终端）：
#   MCP_HTTP_TOKEN=$(head -c 32 /dev/urandom | base64) uv run server.py --transport http
curl -i -X POST http://127.0.0.1:8100/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"curl","version":"1.0"}}}'
# 期望：HTTP/1.1 401 + WWW-Authenticate: Bearer
```

### 7. MCP HTTP 模式 —— 正确 token 初始化并列出工具

```bash
TOKEN='<你的 MCP_HTTP_TOKEN，≥32 字符>'
# ① initialize，拿到 mcp-session-id
curl -si -X POST http://127.0.0.1:8100/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"curl","version":"1.0"}}}' \
  | grep -i 'mcp-session-id'
# ② 用返回的 session id 调 tools/list（应列出 kb_search / kb_ask / gitea_repo_read，无 write 工具）
SID='<上一步的 mcp-session-id>'
curl -s -X POST http://127.0.0.1:8100/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -H "Authorization: Bearer $TOKEN" \
  -H "mcp-session-id: $SID" \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}'
```

### 8. gitleaks 复验

```bash
cd ~/lab/workpilot && gitleaks detect -v
# 期望：no leaks found
```

---

## 四、对 DA-01 的贡献

v0.9.0 完成 DA-01 的 F4（IDE 集成）：MCP 能力有了可复现的配置文档与决策记录，安全边界（只读默认 + 审批写 + token 鉴权 + 白名单）被固化为对外承诺，可直接复用于 Day55（P2 作品集）与 Day56（产品页）；JD 数据为 P2 叙事顺序提供依据（评测 > Agent+Tool Calling > Observability > MCP 单独成章）。
