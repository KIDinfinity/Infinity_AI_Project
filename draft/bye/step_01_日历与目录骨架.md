# 钢琴重构 Step 1 · 日历与目录骨架（新建 gen_piano_plans.py）

> 这是钢琴重构的**第 1 步**。**新建** `gen_piano_plans.py`，只做「90 天日历 + 从零建目录 + 占位 PLAN.md + 输出小节映射文件」。
> 本文件自包含，按它执行即可。

---

## 已确认决策（勿重复确认）

- 总周期 **18 周 × 5 天 = 90 天**；**Day 1 = 2026-12-23（周三）**，90 天末 = 2027-03-22。
- 结构：3 周基本功（Phase 0）+ 15 周曲目（Phase 1/2/3）。
- 「周」= 连续 5 个练习日（含周末）。

## 为什么新建而不是改旧的 `gen_plans.py`

- 旧 `gen_plans.py` 是**填空式**：遍历 `plan_piano` 下**已存在**的 day 目录、只覆盖写 PLAN.md，不建目录、不知道 Phase 0、week 按 7 天算。
- 本次要「全新重启 + Phase 0 基本功」，所以照 `gen_rumb_plans.py` 的方式**从零建目录**。旧 `gen_plans.py` 本次之后**废弃不用**（不删，留在 work 目录备查）。

## 关键事实（本步相关）

### 目录与工具链
- 计划根目录：`/Users/infinity/Documents/a_future/plan/plan_piano`（`OUT` 常量）
- 生成器目录：`/Users/infinity/Documents/a_future/tools/music/work`
- 数据源：`/Users/infinity/Documents/a_future/tools/music/work/structure.json`
  - 结构：`{title, measures:[{index(1-based), right_hand:[{pitch,midi,duration}], left_hand:[...]}]}`
  - **共 106 小节**（98 小节有右手、101 小节有左手）。
- 模板参照：`tools/music/work/gen_rumb_plans.py`（照它的 `build_calendar` / `DAYS` / `main` 结构改写）。

### 目录命名约定（与吉他一致，切分谱工具依赖它）
- `phase_{XX}/week_{XX}/day{NN}_{YYYY-MM-DD}/PLAN.md`
- phase 号：`0..3`（0=基本功）；week 号：`01..18`；day 号：`01..90`（全局连续，不是周内）。
- 切分谱 `04_gen_day_sheets.py` 靠 `phase_XX/week_XX/dayNN_*` 目录名解析 day 号，**命名必须严格遵守**。

---

## 本步改动

文件（新建）：`/Users/infinity/Documents/a_future/tools/music/work/gen_piano_plans.py`

1. 文件头 docstring + `import json, os` + `from datetime import date, timedelta`。
2. 常量：
   ```python
   WORK = "/Users/infinity/Documents/a_future/tools/music/work"
   OUT  = "/Users/infinity/Documents/a_future/plan/plan_piano"
   STRUCT_FILE = os.path.join(WORK, "structure.json")
   MAP_FILE    = os.path.join(WORK, "piano_day_measure_map.json")   # 新文件名，勿与旧 day_measure_map.json 混
   START  = date(2026, 12, 23)
   N_WEEKS = 18
   ```
3. `build_calendar()`：返回 `[{week:int, days:[5 个 'YYYY-MM-DD']}]`。
   - 第 `w` 周（1-based）第 `i` 天（0-based）= `START + timedelta(days=(w-1)*5 + i)`，`.isoformat()` 得到 `'YYYY-MM-DD'`。
4. 扁平化 `DAYS`（先放占位结构，后续 Step 3 填内容）：
   ```python
   DAYS = []
   for w in range(1, N_WEEKS+1):
       for i, dstr in enumerate(build_calendar()[w-1]['days']):
           dayno = (w-1)*5 + i + 1
           DAYS.append(dict(dayno=dayno, week=w, phase=PHASE_OF[w], date=dstr,
                            hand=0, a=0, b=0, title="", tag=""))
   ```
   - 其中 `PHASE_OF[w]` 本步先给占位：`{w: 0 if w<=3 else 1 if w<=8 else 2 if w<=14 else 3}`（Step 3 会复核）。
5. `main()`：
   - 读 `structure.json` 到内存（Step 2/3 用；本步只需确认能读入）。
   - 遍历 `DAYS`，建目录 `OUT/phase_{XX}/week_{XX}/day{NN}_{date}/`，写占位 `PLAN.md`（内容一行 `# Day {dayno:02d} · {date}` 即可，Step 3 会重写为完整内容）。
   - 写 `MAP_FILE`：`{day_no: [a, b]}`，本步先写空 `{}`（Step 3 填曲目小节范围）。
6. 保留 `week_of(dayno) = (dayno-1)//5 + 1` 辅助函数。

> 本步**不写** FUNDAMENTALS / TECH / DAYMAP 具体内容，那些是 Step 2/3。本步只把「日历 + 建目录 + 骨架」跑通。

---

## 本步验收

```bash
cd /Users/infinity/Documents/a_future/tools/music/work
uv run python -c "import gen_piano_plans as g; print(len(g.DAYS)); print([d['date'] for d in g.DAYS[:6]]); print(g.DAYS[-1]['date'])"
```

应看到：`90`；前 6 天为 `12-23 ~ 12-28`；末天为 `2027-03-22`。

再跑 `uv run python gen_piano_plans.py`，然后：

```bash
cd /Users/infinity/Documents/a_future/plan/plan_piano
find . -name PLAN.md | wc -l        # 应为 90
ls phase_00/week_01/               # 应含 day01_2026-12-23/ ... day05_2026-12-27/
```

---

## 下一步

完成并确认后，进入 Step 2（基本功目录 + 技巧模板 + 段落→基本功映射 + 跳转链接）。
