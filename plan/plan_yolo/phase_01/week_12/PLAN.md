# Week 12 PLAN · Q1 整合收尾 + 复盘（Phase01 · 第3月 · 第4周）

## 0. 本周只做一件事

把 Week01-11 的全部产出整理成一份完整可演示的【相机采集 + 模板定位】Demo 文档，并按 `TARGET.md` §6 模板完成 Q1 复盘。

不碰：任何新算法/新功能开发。本周是纯整理 + 复盘周，所有代码只做「跑通确认」和小修复，不加新特性。

## 1. 资产锚点

- M1（Q1 末）里程碑：具备静态图像采集能力 + 基础图像处理脚本 + 第一批副业客户线索（TARGET.md）。
- 本周之后多出来的东西：`docs/demo/q1-demo.md`（Demo 说明文档，区分传统视觉可解决 vs 需要 AI 的缺陷）+ `docs/retro/q1.md`（Q1 复盘）。

## 2. 起点（前置确认）

```bash
cd ~/lab/vision-lab
poetry run pytest -q
poetry run mypy src/visionlab
ls data/captures/metadata.csv       # Week11 的采集元数据
cat docs/biz/outreach.md            # 副业触达记录全貌
```

## 3. 验收清单

- [ ] `poetry run pytest -q` 全绿、`poetry run mypy src/visionlab` 无报错（Week01-11 遗留的小问题本周清掉）
- [ ] 完整跑一遍端到端 Demo：`capture.py` 采集一张新图 → pipeline 判定 OK/NG → 输出带标注的图，整个过程不报错、不需要手动改代码
- [ ] `docs/demo/q1-demo.md` 写清楚：Demo 架构图（文字版流程图即可：相机/导入 → 滤波阈值 → 形态学 → 轮廓/模板定位 → OK-NG判定/定位结果）、运行方式、当前方案能解决的缺陷类型（尺寸异常、形状缺失/破损、是否在视野内）、明确列出当前方案解决不了的缺陷类型（颜色细微差异、复杂纹理瑕疵、细小划痕——这些留给 Q3 项目2 的 AI 方案）
- [ ] `docs/retro/q1.md` 按 `TARGET.md` §6 六个问题逐条回答：技术能力、项目能力、职业进展、副业进展、业务理解、下一阶段调整
- [ ] 复盘中明确列出 Week13 起（phase_02）需要调整的地方（如某个知识点学得不扎实需要补、副业触达方式需要改进等）
- [ ] README.md 根目录更新一个「当前进度」区块，指向 Q1 Demo 文档
- [ ] 已提交并推送，确认远程仓库 README 渲染正常

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 60min | P0 | 清理 pytest/mypy 遗留问题 |
| 工作日晚 ×1 | 75min | P0 | 端到端 Demo 跑通验证 + 截图/录屏留档 |
| 工作日晚 ×1 | 75min | P0 | `docs/demo/q1-demo.md` 撰写 |
| 周末 ×1 | 75min | P0 | `docs/retro/q1.md` 复盘撰写 |
| 周末 ×1 | 45min | P1 | README 更新 + 推送 + 最终检查 |

时间不足时最低保留：端到端 Demo 跑通 + Q1 复盘六问全部回答（Demo 文档可以简化但复盘不能跳过，它是后续 11 个月调整方向的依据）。

## 5. 本周学习要点

- 复盘的价值不在「写了多少字」，在于「有没有导致下周计划调整」：每条复盘结论最好能对应一个具体动作（如「副业触达回复率低 → phase_02 换一种话术/渠道」）。
- 区分「传统视觉能力边界」是给商家、也是给自己定位的关键动作：讲清楚当前方案的成本优势（零成本设备、快速交付）和能力边界（只认得出形状/尺寸类缺陷），避免后续被要求做超出能力范围的需求。
- 整合周最容易出现「测试全绿但 Demo 实际跑不通」的割裂——必须真实跑一次端到端命令行流程并截图/录屏存证，而不是只看单元测试结果。
- 资料：复用 `TARGET.md` §6 复盘模板，无新增外部资料。

## 6. 执行步骤

### Step 1 · 清理遗留问题

```bash
poetry run pytest -q
poetry run mypy src/visionlab
```

把本季度积累的小 TODO/已知问题过一遍，能半小时内修的修掉，修不完的记录到 `docs/notes/backlog.md` 留到 phase_02。

### Step 2 · 端到端 Demo 验证

```bash
poetry run python -m visionlab.capture --mode manual --manual-src /tmp/latest_shot.jpg --seq 1 --note "q1_demo_final"
poetry run python -m visionlab.pipeline --src data/captures/<生成的文件名> --dst data/sample_outputs/q1_demo/final.jpg --ref-area <标定值>
```

截图保存 `data/sample_outputs/q1_demo/final.jpg`，录一段 30-60 秒操作过程备用。

### Step 3 · Demo 文档

`docs/demo/q1-demo.md` 大致结构：

```markdown
# Q1 Demo：相机采集 + 模板定位 + OK/NG 判定

## 流程
相机拍照/导入 → 灰度+滤波去噪 → 自适应阈值分割 → 形态学开运算去噪
→ 轮廓提取筛选 / 模板匹配定位 → 面积+圆度判定 OK/NG → 标注输出 + 元数据落盘

## 运行方式
\`\`\`bash
poetry run python -m visionlab.capture --mode manual --manual-src <path> --seq <n>
poetry run python -m visionlab.pipeline --src <captured> --dst <output> --ref-area <value>
\`\`\`

## 当前方案能解决
- 零件是否缺失/错位（模板匹配定位失败）
- 外形尺寸是否超差（面积阈值）
- 形状是否破损变形（圆度阈值）

## 当前方案解决不了（留给 Q3 项目2 AI 方案）
- 颜色细微色差
- 复杂纹理/印花瑕疵
- 细小划痕、黑点杂质的精细分级
```

### Step 4 · Q1 复盘

`docs/retro/q1.md` 按 `TARGET.md` §6 六问逐条写，每条尽量落到具体动作，例如：

```markdown
## 1. 技术能力
新掌握：poetry工程化、numpy矩阵操作、颜色空间、直方图、滤波、自适应阈值、形态学、轮廓、Canny、模板匹配。
已形成可复用代码：src/visionlab/imaging/* 全部模块化 + 单测覆盖。

## 2. 项目能力
Demo 可独立运行并对外演示（docs/demo/q1-demo.md）。

## 3. 职业进展
...

## 4. 副业进展
触达 N 家商家，回复 M 家，反馈摘要：...

## 5. 业务理解
能讲清楚漏检/误检/方案边界：...

## 6. 下一阶段调整
phase_02 需要补强：...；副业触达方式调整为：...
```

### Step 5 · 更新 README + 提交

在根 README.md 加一个「当前进度」区块，链接到 `docs/demo/q1-demo.md`。

```bash
git add -A
git commit -m "docs(week12): Q1 integration demo + retrospective, close phase_01"
git push
```
