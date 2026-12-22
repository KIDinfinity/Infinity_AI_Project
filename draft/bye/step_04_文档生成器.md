# 钢琴重构 Step 4 · 文档生成器（新建 gen_piano_docs.py）

> 这是钢琴重构的**第 4 步**。**新建** `gen_piano_docs.py`。
> **前置**：Step 1/2/3（`gen_piano_plans.py` 已支持 18 周 + Phase 0 + DAYS/PHASE_OF/PHASE_TITLE/MILESTONE/OUT/META）已完成。本文件自包含。

---

## 已确认决策（勿重复确认）

- 总周期 18 周 × 5 天 = 90 天；Day 1 = 2026-12-23，90 天末 2027-03-22。
- 3 周基本功（Phase 0）+ 15 周曲目（Phase 1/2/3）。
- 里程碑：M1=W8末、M2=W13末、M3=W16末、M4=W18末。
- 曲目：钢琴「诀别书」（抒情曲，无硬性 BPM）。

## 关键事实

- 模板参照：`tools/music/work/gen_rumb_docs.py`（照它结构改写）。
- 从 `gen_piano_plans` 导入：`DAYS, PHASE_OF, PHASE_TITLE, MILESTONE, OUT, META`（若 Step 3 已定义 META，含曲名「诀别书」）。
- 输出目录：`plan/plan_piano/` 顶层三文档 + `phase_XX/README.md` + 每周 `week_XX/README.md` + `week_XX/TASKS.md`（按 `gen_rumb_docs.py` 的 main 结构）。

---

## 本步改动

文件（新建）：`/Users/infinity/Documents/a_future/tools/music/work/gen_piano_docs.py`

1. 新增 `phase_00` 输出（基本功 3 周的 README / week README / TASKS）。
2. `WEEK_THEME` 扩到 18 周：
   - W1-3：基本功主题（坐姿手型 / 键盘与识谱 / 节奏与手指独立性等，按 Step 2 的 15 项分组）。
   - W4-18：曲目主题（按 Step 3 DAYMAP 的每周标题归纳）。
3. `PHASE_GOAL` / `PHASE_EXIT`：加 Phase 0（目标=打牢读谱/手型/节奏/手指地基；出口=能正确视奏+固定手型指法），其余 3 阶段文字按「右手→双手→提速表现」更新。
4. `README.md`：起始日 2026-12-23、总周期 18 周、阶段总览表加 Phase 00、目录树加 phase_00、里程碑时间 M1..M4 更新。
5. `TARGET.md`：里程碑 M1..M4 时间更新；结构说明加「先 3 周基本功、后 15 周曲目，曲目日回链基本功」。
6. `GENERATED_WITH.md`：结构描述改「4 阶段 × 18 周 × 5 天 = 90 天，3 周基本功 + 15 周曲目」。

---

## 本步验收

```bash
cd /Users/infinity/Documents/a_future/tools/music/work
uv run python gen_piano_docs.py
```

检查 `plan/plan_piano/README.md` 的「阶段总览」出现 **Phase 00**、**2026-12-23 起始**、里程碑 **M1..M4**；`phase_00/README.md` 已生成。

---

## 下一步

完成并确认后，进入 Step 5（清理旧产物 + 重新生成 + 切分谱 + 渲染 + 校验）。
