# Week 32 PLAN · 方案对比（Phase03 · 第8月 · 第4周）

## 0. 本周只做一件事

对同一批测试样品分别跑 phase_01 的传统视觉方案（轮廓/阈值）和 Week30-31 的 YOLO 方案，产出量化的效果对比初稿（漏检/误检/耗时/适用场景），作为给客户的方案选型依据。

不碰：OpenVINO 部署（Week33起）。本周只做效果对比，不做部署优化。

## 1. 资产锚点

- 月8里程碑：缺陷检测推理脚本 + 方案对比初稿（phase_03 week_32 README）。
- 本周之后多出来的东西：`docs/reports/traditional_vs_ai_comparison.md` + 对比用的测试脚本。

## 2. 起点（前置确认）

```bash
cd ~/lab/defect-detect
poetry run pytest -q
ls ../vision-lab/src/visionlab/imaging/contours.py   # phase_01 传统视觉方案代码
cat docs/notes/week31.md   # 回顾本周要用的最终 conf/iou 参数
```

## 3. 验收清单

- [ ] 对 Week31 的独立测试集（或扩充到 ≥15 张，覆盖划痕/黑点/正常三种情况）分别跑：（1）传统视觉方案（复用 phase_01 的滤波+阈值+轮廓逻辑，针对「有无异常区域」做二值判断）；（2）YOLO 方案（用 Week31 选定的 conf/iou 参数）
- [ ] 两种方案在同一测试集上的指标对比表：漏检数、误检数、单张图推理耗时（CPU）
- [ ] 至少举 2 个具体案例说明「传统视觉能处理但 AI 过度杀鸡用牛刀」和「传统视觉处理不了但 AI 能处理」的场景差异（结合 Week28 收集的商家难检缺陷样本）
- [ ] 产出价格建议初稿：传统视觉方案 vs AI 检测方案在给客户报价时的价格区间差异建议（AI方案成本更高：标注+训练+算力，定价应体现）
- [ ] `docs/reports/traditional_vs_ai_comparison.md` 整理成客户/面试官可读的格式（不只是原始数字，要有结论性描述）
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 75min | P0 | 传统视觉方案在测试集上批量跑 + 统计 |
| 工作日晚 ×1 | 60min | P0 | YOLO 方案在同一测试集上跑 + 统计（复用 Week31 脚本） |
| 工作日晚 ×1 | 60min | P0 | 耗时对比测试 |
| 周末 ×1 | 75min | P0 | 对比报告撰写 + 案例分析 |
| 周末 ×1 | 30min | P1 | 推送 |

时间不足时最低保留：漏检/误检数字对比表（耗时对比和案例分析文字部分可以简化，但对比表是核心交付）。

## 5. 本周学习要点

- 方案对比的意义不是「证明 AI 更强」，而是「证明在什么场景该用什么方案」：传统视觉方案成本低（不需要标注数据、不需要训练、部署简单）、速度快、结果可解释（能说清楚为什么判定 NG），这些在形状/尺寸类缺陷场景是压倒性优势；AI 方案在处理复杂纹理、颜色细微差异、传统视觉难以用固定阈值描述的缺陷时才体现价值。
- 对比测试必须用「同一批测试数据」才有意义，否则容易得出有偏结论；测试集最好是双方训练/调参阶段都没见过的「独立持出集」。
- 量化耗时对比（CPU 推理时间）有现实意义：传统视觉方案通常毫秒级，深度学习模型（即使是轻量的 YOLOv8n）在 CPU 上可能是几十到几百毫秒，这直接影响能否满足产线节拍要求（即使本阶段只是模拟产线，这个认知也要提前建立）。
- 给客户报价时要讲清楚「AI方案贵在哪」：数据标注的人力时间、模型训练和迭代的时间成本、后续新增缺陷类型需要重新标注训练——这些都是隐性成本，不只是「用了更高级的技术所以更贵」。
- 资料：复用 Week05-08（phase_01）和 Week30-31 已有代码，无新增外部资料。

## 6. 执行步骤

### Step 1 · 传统视觉方案批量测试

写一个简单脚本复用 phase_01 的 pipeline 逻辑（滤波+自适应阈值+轮廓面积判断是否有「异常区域」），对测试集逐张跑，记录判定结果和耗时：

```python
import time

from visionlab.pipeline import run as traditional_run  # 按实际路径调整引用

results = []
for item in test_set:
    start = time.perf_counter()
    # 调用传统视觉判定逻辑，输出是否判定为 NG
    elapsed = time.perf_counter() - start
    results.append({"image": item["image"], "elapsed_ms": elapsed * 1000, "predicted_ng": ...})
```

### Step 2 · YOLO 方案批量测试（复用 Week31）

```bash
poetry run python -m defectdetect.tune_threshold --test-set data/test_holdout/ground_truth.json
```

记录同样的耗时和漏检/误检统计。

### Step 3 · 耗时对比

分别测 10 次取平均值，注意控制变量（同一台机器、关闭其他高负载程序）：

```bash
poetry run python -c "
import time
# 传统视觉耗时测试
start = time.perf_counter()
# ... 跑一次传统视觉判定 ...
print('traditional:', (time.perf_counter()-start)*1000, 'ms')
"
```

### Step 4 · 对比报告

`docs/reports/traditional_vs_ai_comparison.md`：

```markdown
# 传统视觉 vs AI 检测方案对比报告

## 测试条件
测试集：15张样品图（划痕5/黑点5/正常5），CPU：<机器型号>

## 指标对比

| 指标 | 传统视觉方案 | YOLO方案 |
| --- | --- | --- |
| 漏检数 | x | x |
| 误检数 | x | x |
| 单张耗时(ms) | x | x |
| 是否需要标注数据 | 否 | 是（40张标注耗时约X小时）|
| 部署复杂度 | 低（纯OpenCV） | 中（需OpenVINO转换） |

## 案例分析
案例1（传统视觉占优）：垫片外径超差场景，传统视觉用轮廓+像素当量可直接给出精确数值，YOLO方案反而需要额外设计回归模型，杀鸡用牛刀。
案例2（AI占优）：饰品表面细微色差/复杂纹理瑕疵，传统视觉难以用固定阈值稳定区分，YOLO/分类模型能学到更复杂的特征模式。

## 定价建议
- 传统视觉方案POC：800-1500元（开发周期短）
- AI检测方案POC：1500-3000元（含数据标注成本）

## 结论
形状/尺寸类缺陷优先传统视觉；复杂纹理/色差类缺陷才引入AI方案，与TARGET.md「传统视觉优先」原则一致。
```

### Step 5 · 提交

```bash
git add -A
git commit -m "docs(week32): traditional vision vs YOLO comparison report + pricing guidance"
git push
```
