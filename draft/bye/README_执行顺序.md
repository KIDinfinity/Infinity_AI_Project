# 钢琴「诀别书」重构计划 · 分步执行索引

> 把 `plan_piano` 从旧的 12 周（16 周 README / 84 天）**全新重启**为：**3 周基本功（Phase 0）+ 15 周曲目（Phase 1/2/3）**，
> 并在每个曲目日注入「本段运用的基本功」跳转链接（先回基本功复习再弹）。
> 本目录拆分为 5 个**自包含**步骤文件，严格按序执行，无需回头读任何旧计划。

## 执行顺序（严格按此）

| 顺序 | 文件 | 做什么 |
|---|---|---|
| 1 | [step_01_日历与目录骨架.md](./step_01_日历与目录骨架.md) | 新建 `gen_piano_plans.py`：90 天日历 + 从零建目录 |
| 2 | [step_02_基本功与映射.md](./step_02_基本功与映射.md) | 同上文件：基本功目录 + 技巧模板 + 段落→基本功映射 + 跳转链接 |
| 3 | [step_03_DAYMAP与阶段.md](./step_03_DAYMAP与阶段.md) | 同上文件：重写 18 周 DAYMAP / phase / milestone / render_plan |
| 4 | [step_04_文档生成器.md](./step_04_文档生成器.md) | 新建 `gen_piano_docs.py`：README/TARGET/GENERATED_WITH/phase/week 文档 |
| 5 | [step_05_清理与重新生成.md](./step_05_清理与重新生成.md) | 清理旧产物 + 重新生成 + 切分谱 + 渲染 + 校验 |

## 依赖关系

- Step 1 → 2 → 3 都写同一个**新文件** `gen_piano_plans.py`，必须**严格按序**执行（后一步依赖前一步的函数/常量）。
- Step 4 依赖前三步的 `gen_piano_plans.py` 状态（导入 DAYS/PHASE_OF/PHASE_TITLE/MILESTONE/OUT/META 等）。
- Step 5 依赖全部前四步完成。

## 关键路径备忘

- 生成器目录：`/Users/infinity/Documents/a_future/tools/music/work`
  - **新建** `gen_piano_plans.py`（生成 90 个 PLAN.md + `piano_day_measure_map.json`）
  - **新建** `gen_piano_docs.py`（生成 README/TARGET/GENERATED_WITH/phase/week 文档）
  - 数据源：`structure.json`（106 小节，right_hand/left_hand 音符）
- 计划目录：`/Users/infinity/Documents/a_future/plan/plan_piano`
- 切分谱工具（已有，无需改）：
  - `tools/music/score/04_gen_day_sheets.py`（`--plan-root --src full.mxl --map <map>` → 每 day 的 sheet.musicxml/sheet.mid）
  - `tools/music/score/07_render_sheets.py`（`--plan-root` → pdf/png，需 MuseScore mscore）
- 模板参照（**照着镜像改写**）：
  - `tools/music/work/gen_rumb_plans.py`（吉他重构后的完整生成器，结构权威）
  - `tools/music/work/gen_rumb_docs.py`（吉他文档生成器）
  - `draft/rumbling/restructure_steps/`（吉他的同款分步文件，可对照看步骤粒度）

## 已确认决策（全项目统一，勿重复确认）

- 总周期 **18 周 × 5 天 = 90 天**；**Day 1 = 2026-12-23（周三）**，90 天末 = **2027-03-22**。
- 结构：**3 周基本功（Phase 0，W1-3，15 天）+ 15 周曲目（Phase 1/2/3，W4-18，75 天）**。
- 「周」= **连续 5 个练习日（含周末）**，不对齐周一～周五。
- 曲目为钢琴曲「诀别书」，**无硬性 BPM**（用「慢速/中速/原速」语言，不提具体 bpm 数值）。
