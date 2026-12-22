# 钢琴重构 Step 5 · 清理旧产物 + 重新生成 + 切分谱 + 渲染 + 校验

> 这是钢琴重构的**最后一步**。执行清理与全量重新生成。
> **前置**：Step 1/2/3/4 全部完成。本文件自包含。

---

## 已确认决策（勿重复确认）

- 总周期 18 周 × 5 天 = 90 天；Day 1 = 2026-12-23。
- 3 周基本功（Phase 0）+ 15 周曲目（Phase 1/2/3）。

## 关键事实

- 计划目录：`/Users/infinity/Documents/a_future/plan/plan_piano`
- 生成器目录：`/Users/infinity/Documents/a_future/tools/music/work`
  - `gen_piano_plans.py`（Step 1-3 已建：生成 90 个 PLAN.md + `piano_day_measure_map.json`）
  - `gen_piano_docs.py`（Step 4 已建：生成 README/TARGET/GENERATED_WITH/phase/week 文档）
- 切分谱工具（**已有，不改**）：
  - `tools/music/score/04_gen_day_sheets.py --plan-root <plan> --src full.mxl --map <map>`
    - 只对 map 里出现的 day 生成 `sheet/sheet.musicxml` + `sheet/sheet.mid`；**基本功日（不在 map）自动跳过**。
  - `tools/music/score/07_render_sheets.py --plan-root <plan>`（渲染 pdf/png，需 `mscore`）
- `full.mxl` 在 `tools/music/work/full.mxl`（106 小节完整谱，小节号与 structure.json 一致 1-106）。

---

## 本步操作

在 `/Users/infinity/Documents/a_future` 下，先 `git status` 确认，再执行：

```bash
# 1) 删除旧产物（旧 phase_01/02/03 + 顶层三文档）
cd /Users/infinity/Documents/a_future
rm -rf plan/plan_piano/phase_01 plan/plan_piano/phase_02 plan/plan_piano/phase_03
rm -f  plan/plan_piano/README.md plan/plan_piano/TARGET.md plan/plan_piano/GENERATED_WITH.md

# 2) 重新生成 PLAN + 文档
cd tools/music/work
uv run python gen_piano_plans.py
uv run python gen_piano_docs.py

# 3) 切分谱（曲目天）→ sheet.musicxml/sheet.mid
uv run --with music21 python ../score/04_gen_day_sheets.py \
    --plan-root ../../plan/plan_piano --src full.mxl --map piano_day_measure_map.json

# 4) 渲染 pdf/png（需先 brew install --cask musescore）
python3 ../score/07_render_sheets.py --plan-root ../../plan/plan_piano
```

> 若没装 MuseScore，第 4 步可跳过（pdf/png 是锦上添花，musicxml/mid 已足够练习）。

---

## 本步验收

1. 抽查 1 个基本功天（`phase_00/week_01/day01_2026-12-23/`）→ 无 sheet、标题正确、含 TECH 模板内容。
2. 抽查 1 个曲目天 → 有「本段运用的基本功」注解 + 相对跳转链接可点通 + `sheet/sheet.musicxml`、`sheet/sheet.mid` 已生成。
3. 顶层 README 日期/阶段/里程碑正确；`git status` 只出现新目录与改动，无残留旧日期目录。

## 关键校验命令备忘

```bash
cd /Users/infinity/Documents/a_future/tools/music/work
# DAYS 数量与首末日期
uv run python -c "from gen_piano_plans import DAYS; print(len(DAYS), DAYS[0]['date'], DAYS[-1]['date'])"
# 基本功天数（hand==0）与曲目天数
uv run python -c "from gen_piano_plans import DAYS; print(sum(1 for d in DAYS if d['hand']==0), sum(1 for d in DAYS if d['hand']!=0))"
# 小节映射条数（应=75，曲目天）
uv run python -c "import json; print(len(json.load(open('piano_day_measure_map.json'))))"
```

## 整体验收标准（全部满足才算完成）

1. 90 个 PLAN.md，日期 2026-12-23 起连续 90 天，末天 2027-03-22。
2. phase_00 有 15 个基本功天（hand==0，无 sheet），覆盖全部 15 个 slug。
3. 每个曲目天 PLAN.md 含「本段运用的基本功」注解，每个基本功有可点击跳转链接指向对应基本功天。
4. 顶层 README/TARGET/GENERATED_WITH 的日期、阶段、里程碑与 18 周结构一致。
5. 旧日期目录已清理，`git status` 无残留。
6. 曲目天 `sheet/sheet.musicxml` + `sheet/sheet.mid` 正常生成，基本功天正确跳过。
