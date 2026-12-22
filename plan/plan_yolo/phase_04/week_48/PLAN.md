# Week 48 PLAN · 年度复盘 + 副业固化（Phase04 · 第12月 · 第4周）

## 0. 本周只做一件事

完成第一年最终验收：按 `TARGET.md` §6 模板做年度总复盘，副业支线复盘（获客/痛点/报价/踩坑），固化可复用质检脚手架（后续接单只改标定参数/缺陷阈值）。

不碰：任何新功能开发或新技术学习。本周是纯总结收尾周。

## 1. 资产锚点

- M4（Q4 末）最终里程碑：第一年主线（3作品集+求职基础）与副业支线（样品采集能力+商家对接+POC经验）全部达成（TARGET.md + phase_04 README）。
- 本周之后多出来的东西：`docs/retro/year1.md`（年度复盘）+ `docs/biz/year1_biz_retro.md`（副业复盘）+ 固化后的通用质检脚手架模板仓库/文档。

## 2. 起点（前置确认）

```bash
cd ~/lab
for repo in dim-measure defect-detect line-station; do
  echo "=== $repo ==="
  cd $repo && poetry run pytest -q && cd ..
done
cat dim-measure/docs/retro/q1.md 2>/dev/null || true   # 若phase_01-03有过复盘记录一并参考
```

## 3. 验收清单

- [ ] `docs/retro/year1.md` 按 `TARGET.md` §6 六个问题逐条详细回答：技术能力、项目能力、职业进展、副业进展、业务理解、下一阶段调整
- [ ] 确认三个作品集全部可对外展示：三仓库 README 齐全、演示视频可访问、`docker compose up` 均可一键启动验证通过
- [ ] `docs/biz/year1_biz_retro.md` 复盘副业支线：全年获客渠道效果对比（1688私信/社群/演示视频哪个转化率高）、收集到的客户痛点汇总、实际报价区间 vs 计划报价区间的差异、至少 3 个具体的交付/沟通踩坑点及改进建议
- [ ] 梳理并固化一套"轻量化质检脚手架"文档/模板：说明后续接到新客户需求时，基于现有三个项目的代码，只需要改哪些参数（标定参数、公差阈值、缺陷类别、训练数据）就能快速适配新产品，而不是重新开发
- [ ] 面试题库（Week46）+ 简历项目描述（Week46）+ 行业人脉记录（Week47）做一次最终检查更新，确保基于本周完整复盘后的认知是最新的
- [ ] 明确写出第二年（或接下来的计划周期）需要优先调整的 3-5 条具体行动项（不是空泛的"继续努力"，要具体到"学什么/改什么/做什么"）
- [ ] 已提交并推送（所有相关仓库）

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 75min | P0 | 三仓库最终验收检查（pytest+docker+README） |
| 工作日晚 ×1 | 90min | P0 | 年度复盘撰写（技术/项目/职业三部分） |
| 工作日晚 ×1 | 75min | P0 | 副业复盘撰写 + 质检脚手架固化文档 |
| 周末 ×1 | 60min | P0 | 业务理解/下一阶段调整部分 + 求职材料最终检查 |
| 周末 ×1 | 30min | P1 | 全部仓库最终提交推送 |

时间不足时最低保留：年度复盘六问全部回答（即使简略）+ 三仓库最终验收检查通过（这是全年成果的最终证明，不能省略）。

## 5. 本周学习要点

- 年度复盘的价值不在于总结"做了什么"，而在于诚实评估"哪些假设被验证、哪些被证伪"：比如最初计划的某个技术方向投入是否值得、副业获客渠道的真实效果和预期是否吻合，这些发现应该直接指导下一阶段的资源分配。
- "固化脚手架"是把一年积累的经验转化为可复用资产的关键一步：真正的技术复利不是"学了很多东西"，而是"沉淀出一套下次能更快复用的工具/模板"，这也是副业能否规模化（接单效率提升）的核心前提。
- 第二年行动项要具体可执行：对比"继续提升技术能力" vs "针对Week47发现的PLC/Modbus技能缺口，用2周时间做一个Modbus通信的最小demo"，后者才是真正能检验是否完成的行动项。
- 资料：复用 `TARGET.md` §5、§6 的副业规则和复盘模板，无新增外部资料。

## 6. 执行步骤

### Step 1 · 三仓库最终验收

```bash
for repo in dim-measure defect-detect line-station; do
  cd ~/lab/$repo
  poetry run pytest -q
  docker compose up -d 2>/dev/null || true
  sleep 2
  curl -sf http://localhost:$(grep -oE '[0-9]{4}' docker-compose.yml | head -1)/health && echo " [$repo OK]"
  docker compose down 2>/dev/null || true
  cd ~/lab
done
```

### Step 2 · 年度复盘

`docs/retro/year1.md`（建议放在三个仓库之外的个人笔记空间，或选一个仓库作为汇总位置）：

```markdown
# 第一年（工业视觉转型）年度复盘

## 1. 技术能力
新掌握：Python工程化、OpenCV全套传统视觉（滤波/阈值/形态学/轮廓/边缘/模板匹配）、
相机标定/测量、PyTorch迁移学习、YOLO目标检测、OpenVINO部署、FastAPI/Docker/Web看板全栈工程化能力。
已形成可复用代码：三个独立可运行的作品集项目仓库。

## 2. 项目能力
三个作品集全部完工并可演示：
- 项目1 工业零件尺寸测量系统（Week24交付）
- 项目2 表面缺陷检测系统（Week36交付）
- 项目3 模拟产线视觉检测工作站（Week44交付）

## 3. 职业进展
距离初级工业视觉岗位还差：<根据Week47摸底结果填写，如PLC/Modbus实操经验>

## 4. 副业进展
触达商家总数：X家，POC完成：X个，获取真实客户案例：是/否

## 5. 业务理解
能否讲清楚漏检/误检/节拍/成本取舍：是，参见Week32方案对比报告。

## 6. 下一阶段调整（具体行动项）
1. ...
2. ...
3. ...
```

### Step 3 · 副业复盘

`docs/biz/year1_biz_retro.md`：

```markdown
# 第一年副业支线复盘

## 获客渠道效果
| 渠道 | 触达数 | 回复数 | 转化为POC数 |
| --- | --- | --- | --- |

## 客户痛点汇总
...

## 报价实际 vs 计划
计划：POC 800-2000元 / 系统交付 3000-8000元
实际：...

## 踩坑点
1. ...
2. ...
3. ...

## 下一年副业计划
...
```

### Step 4 · 固化质检脚手架文档

```markdown
# 轻量化质检脚手架复用指南

接到新产品质检需求时，按以下顺序快速适配（基于 dim-measure / defect-detect 现有代码）：

1. 标定：针对新相机/新工位重新跑一次 Week14 标定流程，更新 configs/calib_params.json
2. 像素当量：针对新工位高度重新做 Week18 标尺标定
3. 测量阈值：修改 nominal尺寸/公差参数（无需改代码，接口参数传入）
4. 缺陷检测：若需要新缺陷类型，补充标注数据集 → 复用 Week26-28 训练流程微调模型
5. 部署：直接复用现有 docker-compose.yml，仅替换 configs/models 挂载内容
```

### Step 5 · 最终提交

```bash
for repo in dim-measure defect-detect line-station; do
  cd ~/lab/$repo
  git add -A
  git commit -m "docs(week48): year1 retrospective, biz retro, reusable scaffold guide"
  git push
  cd ~/lab
done
```
