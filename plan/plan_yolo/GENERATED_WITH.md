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
- `plan/plan_ai/phase_01/week_04/day15_20261019/PLAN.md` — PLAN.md 结构参照（本周只做一件事/资产锚点/起点确认/验收清单/时间块/学习要点/执行步骤），用于补充 phase_01 每周的周级别 PLAN.md（而非逐日拆解）

## 2.1 phase_01–04 周级别 PLAN.md 补充记录（全年 48 周已全部补齐）
- 范围：`phase_01/week_01/PLAN.md` … `phase_04/week_48/PLAN.md`，共 48 份，内容在各自 README.md 验收标准基础上补充为可直接执行的命令/代码/验收步骤
- 仓库/项目线约定：
  - `~/lab/vision-lab`（phase_01，poetry+src-layout脚手架）：Week01脚手架 → Week02类型注解/numpy → Week03读写/ROI/直方图/颜色空间 → Week05-08滤波/阈值/形态学/轮廓/OK-NG pipeline → Week09-11边缘检测/模板匹配/采集标准化 → Week12 Q1整合复盘
  - `~/lab/dim-measure`（phase_02，项目1：工业零件尺寸测量系统）：Week13-16标定（理论→实操→畸变校正→持久化） → Week17-20透视变换/像素当量/测量逻辑/误差分析 → Week21-24 FastAPI/SQLite/Web看板/Docker交付
  - `~/lab/defect-detect`（phase_03，项目2：表面缺陷检测系统）：Week25-28 PyTorch基础/迁移学习/评估指标/分类模型导出 → Week29-32 YOLO标注/训练/调优/方案对比 → Week33-36 OpenVINO转换/推理API/性能评估/交付
  - `~/lab/line-station`（phase_04，项目3：模拟产线视觉检测工作站）：Week37-40批次工单/归档追溯/异常处理/产线模拟整合 → Week41-44能力整合(调用项目1+2)/Docker编排/边界测试/项目3交付 → Week45-48仓库包装/简历面试/人脉摸底/年度复盘
- 仍未验证：文中命令/代码未在真实环境跑通，用户实际执行时需按自己的相机硬件（佳能80D/富士X100VI）、是否支持gphoto2、本地算力（CPU训练YOLO/PyTorch耗时）等实际情况调整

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
