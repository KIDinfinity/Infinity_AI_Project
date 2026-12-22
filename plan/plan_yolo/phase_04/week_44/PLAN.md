# Week 44 PLAN · 项目3 交付 + POC（Phase04 · 第11月 · 第4周）

## 0. 本周只做一件事

完成项目3【模拟产线视觉检测工作站】整体交付（统一质量看板+README+演示视频），三个作品集全部完工；如有合适商家，启动1个小POC交付并记录全过程。

不碰：仓库统一包装/简历准备（Week45起）。本周止步于「项目3本身可对外展示」。

## 1. 资产锚点

- M4（Q4 末）里程碑前置：三项作品集全部完工（TARGET.md + phase_04 README）。
- 本周之后多出来的东西：`docs/demo/project3-demo.md` + 统一质量看板截图 + （如有）POC 交付记录。

## 2. 起点（前置确认）

```bash
cd ~/lab/line-station
docker compose up -d
curl http://localhost:8002/health
poetry run pytest -q
```

## 3. 验收清单

- [ ] 统一质量看板（复用 Week23 模式，扩展为同时展示测量模式和缺陷检测模式的历史记录+统计），能按批次查看工单明细和异常记录
- [ ] 完整跑一次端到端演示：触发一个批次（含切换测量/缺陷两种模式）→ 看板展示结果 → 模拟异常场景触发 → 查看异常记录 → 任选一个工单做追溯查询
- [ ] `docs/demo/project3-demo.md` 整理：架构图（整合项目1+2+3的完整数据流）、运行方式、核心能力清单（模式切换/批次追溯/异常处理/NG信号）
- [ ] 三个作品集仓库（dim-measure/defect-detect/line-station）各自的 README 相互链接引用，形成完整的作品集矩阵
- [ ] 录制 1 段 3-5 分钟综合演示视频，展示三个项目如何串联（可以是"项目3调用项目1+2能力"的视角讲解）
- [ ] 检查 `docs/biz/outreach.md`/`hard_defects.md` 等记录，若有商家明确表达合作意向，启动一次小规模 POC 交付（哪怕只是免费测试），记录沟通、调试、交付过程中的踩坑点到 `docs/biz/poc_log.md`；若暂无合适商家，在文档中明确记录原因和下一步计划，不强行凑数
- [ ] 已提交并推送（三个仓库分别提交）

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 90min | P0 | 统一质量看板扩展（双模式展示） |
| 工作日晚 ×1 | 75min | P0 | 端到端演示验证 + 项目3 demo 文档 |
| 工作日晚 ×1 | 60min | P0 | 三仓库 README 互相链接整理 |
| 周末 ×1 | 75min | P0 | 演示视频录制 |
| 周末 ×1 | 45min | P1 | POC 跟进（如有）/ 推送 |

时间不足时最低保留：端到端演示跑通 + demo 文档（POC 和视频可以视实际商家情况灵活处理，但三个作品集完工的核心验收不能妥协）。

## 5. 本周学习要点

- 三个独立项目组合成"作品集矩阵"时，相互引用的 README 链接本身就是一种叙事：让面试官/客户能从任意一个项目入口，理解它在整体技术路线里的位置（项目1解决尺寸测量、项目2解决缺陷识别、项目3展示系统集成能力），比孤立展示三个不相关的仓库更有说服力。
- POC 交付即使不收费也要走"正式流程"：明确约定测试范围、给出书面测试报告、记录客户反馈——这是为了积累真实的"交付经验"而不只是"技术验证"，后者和能不能真正服务客户是两回事。
- 真实商家合作的时机不可控是正常现象：全年副业目标是"跑通交付链路、拿到1个案例"，不是"必须在Week44这一周刚好有POC机会"；如果暂时没有，诚实记录现状、总结目前为止积累的商家资源和下一步获客动作，本身也是有价值的产出。
- 资料：复用前序各周已学内容，无新增外部资料。

## 6. 执行步骤

### Step 1 · 统一质量看板扩展

在 `line-station` 的看板模板中增加模式筛选（measure/defect）和批次级汇总视图，复用 Week23 的 Jinja2 模式，表格增加"检测模式"列，统计摘要按模式分别展示。

### Step 2 · 端到端演示验证

```bash
curl -X POST "http://localhost:8002/batches/trigger?batch_size=5&mode=measure"
curl -X POST "http://localhost:8002/batches/trigger?batch_size=5&mode=defect"
# 浏览器访问看板，确认两个批次都能看到，筛选功能正常
# 查一个工单做追溯
poetry run python -c "
from linestation.archive import find_batch_by_db
import glob
sample = glob.glob('data/archive/**/*.jpg', recursive=True)[0]
print(find_batch_by_db(sample))
"
```

### Step 3 · demo 文档

`docs/demo/project3-demo.md`：

```markdown
# 项目3 Demo：模拟产线视觉检测工作站

## 整体架构
相机采集/模拟 → [批次工单模型] → [模式路由: 测量/缺陷检测]
  → 测量模式调用 dim-measure 核心算法
  → 缺陷模式调用 defect-detect OpenVINO 推理
→ [归档+追溯] → [异常处理/看门狗] → [统一质量看板] → NG信号输出(预留PLC对接接口)

## 运行方式
\`\`\`bash
cd ~/lab && docker compose up -d
curl -X POST "http://localhost:8002/batches/trigger?batch_size=10&mode=measure"
# 浏览器访问 http://localhost:8002/ 查看看板
\`\`\`

## 核心能力
- 批次/工单管理 + 图像归档追溯
- 测量/缺陷检测模式切换
- 异常超时/断线处理，不影响后续工单继续处理
- 历史数据回放验证
- 模拟OK/NG信号输出
```

### Step 4 · 三仓库 README 互联

在 `dim-measure`、`defect-detect`、`line-station` 三个 README 顶部分别加一段：

```markdown
> 本项目是「工业视觉第一年作品集」的一部分，另见 [项目1: xxx](...) / [项目2: xxx](...) / [项目3: xxx](...)
```

### Step 5 · POC 跟进（如有）

`docs/biz/poc_log.md`（在任一仓库记录即可，建议放在 line-station 或独立的业务记录仓库）：

```markdown
| 商家 | POC内容 | 开始日期 | 状态 | 踩坑点 | 客户反馈 |
| --- | --- | --- | --- | --- | --- |
```

若暂无 POC 机会，记录：「截至Week44，已触达商家X家，意向明确Y家，暂未达成POC，下一步计划：...」

### Step 6 · 提交（三个仓库）

```bash
cd ~/lab/line-station && git add -A && git commit -m "feat(week44): project3 delivery - unified dashboard, demo doc, POC tracking" && git push
cd ~/lab/dim-measure && git add -A && git commit -m "docs(week44): cross-link portfolio projects" && git push
cd ~/lab/defect-detect && git add -A && git commit -m "docs(week44): cross-link portfolio projects" && git push
```
