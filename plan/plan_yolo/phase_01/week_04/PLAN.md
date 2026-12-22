# Week 04 PLAN · 整合验收 + 义乌样品采购 + 商家触达（Phase01 · 第1月 · 第4周）

## 0. 本周只做一件事

把前 3 周的脚手架 + 图像处理脚本整理成一份对外可展示的仓库（统一 README + 目录说明）；同步完成副业支线第一步：1688 采购样品 + 私信触达商家收集痛点。

不碰：任何新算法逻辑（滤波/阈值/轮廓都是 Week05 起）；本周代码只做整理、补文档、补测试，不加新功能。

## 1. 资产锚点

- 第1月验收点（phase_01 README）：仓库结构规范 + 可独立运行的图像处理脚本；同时是副业支线第一个动作。
- 本周之后多出来的东西：`~/lab/vision-lab` 的 README 达到「别人 clone 下来不用问你就能跑起来」的水平；`docs/biz/` 下有采购记录 + 商家触达记录；手头有 1 批实物样品。

## 2. 起点（前置确认）

```bash
cd ~/lab/vision-lab
poetry run pytest -q                 # Week01-03 的测试应全部通过
poetry run mypy src/visionlab        # 类型检查应干净
find data/sample_outputs -type f     # 确认 Week03 产出的对比图还在
mkdir -p docs/biz
```

## 3. 验收清单

- [ ] README.md 顶部有「30 秒跑起来」区块：`git clone → poetry install → poetry run pytest → poetry run python -m visionlab.demo`，新开一个终端照着做能一次成功
- [ ] 目录树写进 README（`src/visionlab/imaging/`、`configs/`、`tests/`、`docs/`），每个顶层目录一句话说明用途
- [ ] `poetry run pytest -q` 全绿，`poetry run mypy src/visionlab` 无报错
- [ ] 四个 Week03 脚本各跑一次，README 里贴一条真实命令示例（不是伪代码）
- [ ] `docs/biz/samples.md` 记录采购清单：品类（五金垫片/密封圈/塑料饰品/注塑小零件）、数量、单价、1688 链接、到货日期
- [ ] `docs/biz/outreach.md` 记录商家触达：已私信商家数量 ≥5（目标，视实际情况调整）、商家名称/品类、私信内容模板、回复情况
- [ ] 已提交并推送，仓库在远程平台（GitHub/Gitea）上可直接浏览 README 渲染效果

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 60min | P0 | README 整理（30秒跑起来 + 目录树说明） |
| 工作日晚 ×1 | 60min | P0 | 补缺的单测 + mypy 修复，让 CI 级别检查全绿 |
| 工作日晚 ×1 | 60min | P0 | 1688 选品下单（五金垫片/密封圈/塑料饰品/注塑小零件） |
| 周末 ×1 | 90min | P0 | 写服务介绍话术 + 私信触达商家（批量发送） |
| 周末 ×1 | 60min | P1 | docs/biz 记录整理 + 推送 |

时间不足时最低保留：README 整理 + pytest 全绿 + 完成采购下单（商家触达数量可以降低但不能跳过）。

## 5. 本周学习要点

- 好 README 的检验标准不是「写了多少」，而是「陌生人能不能不问你就跑起来」：永远从「如何运行」写起，架构说明放后面。
- 整合阶段最容易踩的坑是「顺手加新功能」——本周严格只做整理和补测试，新想法记到 backlog，留到后续周。
- 副业第一步不是卖方案，是收集真实痛点：私信话术聚焦「免费/低价帮你看一下当前质检方式的问题」，而不是直接报价。
- 资料：https://www.makeareadme.com/ 、1688 商家联系通常走旺旺/短视频私信，先列候选商家名单再统一发送，避免临时现想话术。

## 6. 执行步骤

### Step 1 · README 整理

```markdown
# vision-lab

工业视觉学习与作品集项目脚手架（Phase01 起步）。

## 30 秒跑起来

\`\`\`bash
git clone <repo-url> && cd vision-lab
poetry install
poetry run pytest -q
poetry run python -m visionlab.demo
\`\`\`

## 目录结构

- `src/visionlab/` — 核心代码（`imaging/` 图像处理脚本、`config.py` 配置、`logging_setup.py` 日志）
- `configs/` — yaml 配置文件
- `data/` — 本地样本图（不提交，见 .gitignore）/ `sample_outputs/` 处理结果对比图
- `tests/` — pytest 单测
- `docs/notes/` — 每周学习笔记
- `docs/biz/` — 副业支线记录（采购、商家触达）

## 已实现脚本

| 脚本 | 用途 | 示例命令 |
| --- | --- | --- |
| `visionlab.imaging.io_utils` | 读写 | `poetry run python -m visionlab.imaging.io_utils --src data/sample.jpg --dst data/sample_outputs/copy.jpg` |
| `visionlab.imaging.roi` | ROI 裁剪 | `poetry run python -m visionlab.imaging.roi --src data/sample.jpg --box 50,50,200,200 --dst data/sample_outputs/roi.jpg` |
| `visionlab.imaging.histogram` | 直方图均衡 | `poetry run python -m visionlab.imaging.histogram --src data/sample.jpg --dst data/sample_outputs/eq.jpg` |
| `visionlab.imaging.color_space` | 颜色空间转换 | `poetry run python -m visionlab.imaging.color_space --src data/sample.jpg --mode hsv --dst data/sample_outputs/hsv.jpg` |
```

实际跑一遍「30 秒跑起来」区块里的命令，确认和文档一致。

### Step 2 · 查漏补缺

```bash
poetry run pytest -q
poetry run mypy src/visionlab
```

有报错就修，没有新功能可加。

### Step 3 · 1688 采购

1. 搜索关键词：「五金垫片 现货」「硅胶密封圈 批发」「塑料小饰品 现货」「注塑小零件 来料加工」。
2. 每类选 1–2 家店铺，各拍 10–20 件（小单起订，几十到一两百元/类），记录到 `docs/biz/samples.md`：

```markdown
| 品类 | 店铺/链接 | 数量 | 单价 | 下单日期 | 预计到货 |
| --- | --- | --- | --- | --- | --- |
| 五金垫片 | 1688.com/xxx | 20 | 0.3元 | 2026-xx-xx | 2026-xx-xx |
```

### Step 4 · 商家触达话术 + 私信

`docs/biz/outreach.md` 先写话术模板：

```markdown
## 话术模板

您好，我是做工业视觉质检方案的个人开发者，最近在研究五金/饰品类产品的低成本外观/尺寸检测（不用买贵的工业设备）。
想了解一下您目前质检主要靠人工还是有工具？有没有漏检/效率方面的困扰？
如果方便，我可以免费帮您的样品做一次检测 Demo，供参考。

## 触达记录

| 商家 | 品类 | 渠道 | 日期 | 是否回复 | 备注 |
| --- | --- | --- | --- | --- | --- |
```

选 5–10 家 1688 商家私信发送，逐条记录到表格。

### Step 5 · 提交

```bash
git add -A
git commit -m "chore(week04): polish README, finish Q1 month1 integration + biz outreach"
git push
```
