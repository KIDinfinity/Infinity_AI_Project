# 重构计划 · 分步执行索引

> `restructure_plan.md` 已拆分为 5 个**自包含**步骤文件，按顺序逐个执行即可。
> 每个步骤文件都内含「已确认决策 + 关键事实」，新 chat 直接打开对应文件即可动手，无需回头读原计划。

## 执行顺序（严格按此）

| 顺序 | 文件 | 改哪个生成器 | 做什么 |
|---|---|---|---|
| 1 | [step_01_日历_90天.md](./step_01_日历_90天.md) | `gen_rumb_plans.py` | 90 天连续日历（12-23 起） |
| 2 | [step_02_基本功目录与技巧映射.md](./step_02_基本功目录与技巧映射.md) | `gen_rumb_plans.py` | 基本功目录 + 技巧映射 + 注入注解 |
| 3 | [step_03_重写DAYMAP与阶段.md](./step_03_重写DAYMAP与阶段.md) | `gen_rumb_plans.py` | 重写 DAYMAP / phase / milestone（18 周） |
| 4 | [step_04_文档生成器.md](./step_04_文档生成器.md) | `gen_rumb_docs.py` | 更新 README/TARGET/GENERATED_WITH |
| 5 | [step_05_清理与重新生成.md](./step_05_清理与重新生成.md) | 全部重跑 | 清理旧产物 + 重新生成 + 校验 |

## 依赖关系

- Step 1 → Step 2 → Step 3 都改同一个文件 `gen_rumb_plans.py`，必须**严格按序**执行。
- Step 4 依赖前三步的 `gen_rumb_plans.py` 状态（导入 DAYS/PHASE_OF 等）。
- Step 5 依赖全部前四步完成。

## 关键路径备忘

- 生成器目录：`/Users/infinity/Documents/a_future/tools/music/work`
- 计划目录：`/Users/infinity/Documents/a_future/plan/plan_guitar_rumbling`
- 原计划全文：`../restructure_plan.md`（如某步需要更完整上下文，可回看）
