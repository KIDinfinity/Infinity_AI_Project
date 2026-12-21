# GENERATED_WITH — 本 plan 的生成与落地记录

> 记录「工业视觉第一年学习路线」周级别计划从生成到落地用了哪些东西，方便复现或迁移。

## 1. 规划方式
- 驱动来源：`draft/openCV/firstYearPlan.md`（用户已有的第一年学习路线草稿，季度+月度粒度）
- 用户要求：按此 plan 生成**周级别**计划（不展开到逐日 PLAN），放入 `plan/plan_yolo/`
- 拆解原则：4 季度 → 4 phase；每月 → 4 周；把原文每月的「学习目标/知识点/实践任务/里程碑/副业动作/验收标准」拆分到对应 4 周，知识点按 ✅深耕/🟡了解标记原样保留

## 2. 用到的 prompt / 文档
- `draft/openCV/firstYearPlan.md` — 唯一内容来源，所有周的知识点/实践/验收均来自该文件
- `prompt/target_plan_prompt.md` — 目录结构与 README/TARGET/GENERATED_WITH 命名规范参照（本计划只落地到周级别，未生成逐日 PLAN.md）
- `plan/plan_guitar_compose/` — phase/week README 风格参照

## 3. 用到的工具 / 脚本
| 工具/脚本 | 作用 | 状态 |
| --- | --- | --- |
| 无 | — | — |

## 4. 用到的 agent / skill
- 无（规划由主对话完成）

## 5. 外部依赖 / 环境
- Python 3.10+、Poetry、NumPy、OpenCV、PyTorch、OpenVINO、Docker（随各周实践任务逐步引入，具体版本执行时再定）
- 佳能 80D / 富士 X100VI（现有采集设备）

## 6. 关键产物
- `plan_yolo/TARGET.md` — 目标蓝图（3 作品集 + 4 个季度里程碑 + 延期清单 + 副业规则 + 季度复盘模板）
- `plan_yolo/phase_01/` … `phase_04/` — 4 个季度，共 48 周的 `week_NN/README.md`
- 原始来源 `draft/openCV/firstYearPlan.md` 保持不变，作为长期参照
