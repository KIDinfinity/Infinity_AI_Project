# 重构计划 Step 5 · 清理旧产物 + 重新生成 + 校验

> 这是 `restructure_plan.md` 拆分后的**最后一步**。执行清理与全量重新生成。
> **前置**：Step 1/2/3/4 全部完成。本文件自包含。

---

## 已确认决策（勿重复确认）

- 总周期：**18 周 × 5 天 = 90 天**；**Day 1 = 2026-12-23（周三）**
- 结构：**3 周基本功（Phase 0）+ 15 周曲目（Phase 1/2/3）**

---

## 关键事实

### 目录与工具链
- 计划目录：`/Users/infinity/Documents/a_future/plan/plan_guitar_rumbling`
- 生成器目录：`/Users/infinity/Documents/a_future/tools/music/work`
  - `gen_rumb_plans.py`（Step 1-3 已改，生成 PLAN.md + 顶层 README）
  - `gen_rumb_docs.py`（Step 4 已改，生成 README/TARGET/GENERATED_WITH/phase/week 文档）
  - `gen_rumb_sheets.py`（切分谱 → 每 day 的 sheet.gp5/sheet.pdf）

### gen_rumb_sheets.py 行为
- `from gen_rumb_plans import DAYS, META, OUT, PHASE_OF, TRACK_NAME`
- 遍历 DAYS，`track==0` 跳过；曲目天切 gp5 +（--pdf）渲染 pdf
- **基本功天（track 0）会自动跳过，无需改它**，只要 DAYS 结构对，重跑即可

---

## 本步操作

在 `/Users/infinity/Documents/a_future` 下，先 `git status` 确认，再执行：

```bash
# 1) 删除旧生成物（旧的 phase_01/02/03 旧日期文件夹 + 顶层三文档）
cd /Users/infinity/Documents/a_future
rm -rf plan/plan_guitar_rumbling/phase_01 plan/plan_guitar_rumbling/phase_02 plan/plan_guitar_rumbling/phase_03
rm -f  plan/plan_guitar_rumbling/README.md plan/plan_guitar_rumbling/TARGET.md plan/plan_guitar_rumbling/GENERATED_WITH.md

# 2) 重新生成
cd tools/music/work
uv run python gen_rumb_plans.py
uv run python gen_rumb_docs.py
uv run --with PyGuitarPro python gen_rumb_sheets.py --pdf
```

---

## 本步验收

1. 抽查 1 个基本功天（`phase_00/week_01/day01_...`）→ 无谱面、无 sheet、标题正确
2. 抽查 1 个曲目天 → 有「本段技巧/节奏型」注解 + 相对跳转链接可点通
3. 顶层 README 日期/阶段正确；`git status` 只出现新目录与改动，无残留旧日期目录

---

## 关键校验命令备忘

```bash
cd /Users/infinity/Documents/a_future/tools/music/work
# 看 DAYS 数量与日期
uv run python -c "from gen_rumb_plans import DAYS; print(len(DAYS), DAYS[0]['date'], DAYS[-1]['date'])"
# 看某个曲目日的技巧映射
uv run python -c "from gen_rumb_plans import section_techs; print(section_techs(2,13,16))"
# 看某个 day 渲染出的注解块
uv run python -c "from gen_rumb_plans import DAYS, render_plan; print(render_plan(DAYS[20], DAYS[19], DAYS[21])[:2000])"
```

---

## 整体验收标准（全部满足才算完成）

1. 90 个 PLAN.md，日期 2026-12-23 起连续 90 天。
2. phase_00 有 15 个基本功天（track=0，无 sheet），覆盖全部 slug。
3. 每个曲目天 PLAN.md 含「本段技巧/节奏型」注解，且每个技巧/节奏有可点击的跳转链接指向对应基本功天。
4. 顶层 README/TARGET/GENERATED_WITH 的日期、阶段、里程碑与 18 周结构一致。
5. 旧日期目录已清理，`git status` 无残留。
6. 分谱（sheet.gp5/pdf）对曲目天正常生成、基本功天正确跳过。
