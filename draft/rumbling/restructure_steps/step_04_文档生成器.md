# 重构计划 Step 4 · 更新文档生成器

> 这是 `restructure_plan.md` 拆分后的**第 4 步**。只改 `gen_rumb_docs.py`。
> **前置**：Step 1/2/3（`gen_rumb_plans.py` 已支持 18 周 + Phase 0）已完成。本文件自包含。

---

## 已确认决策（勿重复确认）

- 总周期：**18 周 × 5 天 = 90 天**；**Day 1 = 2026-12-23（周三）**
- 结构：**3 周基本功（Phase 0）+ 15 周曲目（Phase 1/2/3）**
- 里程碑时间点：M1=W8 末、M2=W11 末、M3=W14 末、M4=W15 末、M5=W18 末

---

## 关键事实

### 目录与工具链
- 生成器：`/Users/infinity/Documents/a_future/tools/music/work/gen_rumb_docs.py`（本步改这里）
- 输出：`README.md` / `TARGET.md` / `GENERATED_WITH.md` + phase README + week README/TASKS

### gen_rumb_docs.py 现有结构
- `from gen_rumb_plans import DAYS, PHASE_OF, PHASE_TITLE, MILESTONE, TRACK_NAME, OUT, META`
- `WEEK_THEME`（1-16）、`PHASE_GOAL`（1-3）、`PHASE_EXIT`（1-3）
- `week_table(week)`、`main()` 生成 README/TARGET/GENERATED_WITH + phase README + week README/TASKS

---

## 本步改动

文件：`gen_rumb_docs.py`

1. 新增 `phase_00` 输出（基本功 3 周的 README / week README / TASKS）
2. `WEEK_THEME` 扩到 18 周（W1-3 基本功主题，W4-18 曲目主题）
3. `PHASE_GOAL` / `PHASE_EXIT` 加 Phase 0，其余 3 阶段文字更新
4. `README.md`：日期改 2026-12-23 起、总周期 18 周、阶段表加 Phase 00、目录树加 phase_00、里程碑时间更新
5. `TARGET.md`：里程碑 M1..M5 时间更新、结构说明加「先基本功后曲目」
6. `GENERATED_WITH.md`：结构描述改「4 阶段 × 18 周 × 5 天 = 90 天」

---

## 本步验收

跑完后检查 `README.md` 的「阶段总览」出现 **Phase 00** 与 **12-23 起始日期**。

---

## 下一步

完成并确认后，进入 Step 5（清理旧产物 + 重新生成 + 校验）。
