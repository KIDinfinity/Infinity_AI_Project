# 重构计划 — plan_guitar_rumbling「基本功先行」改造

> 目标：把现有「太激进」（直接上手学曲）的吉他计划，改成
> **① 先练曲目所需基本功 → ② 再学曲目 → ③ 曲目每段标注用到的技巧/节奏型，并跳转回基本功 plan 复习**。
> 本文档是给新 chat 分步执行的完整执行手册，可独立照做。

---

## 0. 已确认决策（不要重新问）

- 总周期：**18 周 × 5 天 = 90 天**
- **Day 1 = 2026-12-23（周三）**
- 结构：**3 周基本功（Phase 0）+ 15 周曲目（Phase 1/2/3）**
- 「周」约定：**连续 5 个练习日（含周末）**，不再对齐周一～周五。理由：从周三起算，若对齐 Mon-Fri 第一周只剩 3 天会破坏 5 天 DAYMAP 结构。直接用连续 5 天块。

---

## 1. 关键事实（新 chat 直接据此动手，不必重做分析）

### 目录与工具链
- 计划目录：`/Users/infinity/Documents/a_future/plan/plan_guitar_rumbling`
- 生成器（本次要改的核心）：
  - `/Users/infinity/Documents/a_future/tools/music/work/gen_rumb_plans.py`（~587 行，生成所有 PLAN.md + 顶层 README）
  - `/Users/infinity/Documents/a_future/tools/music/work/gen_rumb_docs.py`（生成 README/TARGET/GENERATED_WITH/phase/week 文档）
  - `/Users/infinity/Documents/a_future/tools/music/work/gen_rumb_sheets.py`（切分谱 → 每 day 的 sheet.gp5/sheet.pdf）
  - 数据源：`/Users/infinity/Documents/a_future/tools/music/work/rumb_data.json`
  - 总谱源：`/Users/infinity/Documents/a_future/draft/rumbling/rumb_stand.gp5`

### gen_rumb_plans.py 现有结构（改这里）
- `META` / `TRACKS` / `CAL`（`CAL = DATA['calendar']`，16 周 Mon-Fri）
- `TECH`：10 个练习模板 dict（hold/pick/fret/power/solo/rhythm/clean/assemble/speed/record），每个含 title/check/tips/steps/traps/keep
- `FX_LABEL`：fx key → 中文（pm=闷音、hammer=击弦、slide=滑音、harmonic=泛音、tremolo=震音拨、bend=推弦、letRing=延音…）
- `render_tab()` / `practice_detail()` / `describe_measure()` / `beat_label()` / `power_chord()`
- `DAYMAP`：`{week: [seg(...) x5]}`，`seg(track,a,b,title,tag)`；`track=0` 表示基本功日（无谱面）
- `MILESTONE`：week → (M编号, 描述)
- `PHASE_OF`：week → phase（`1 if w<=5 else 2 if w<=11 else 3`）
- `PHASE_TITLE`：phase → 标题
- `week_of(dayno) = (dayno-1)//5 + 1`
- `DAYS` 扁平化循环：`for w in range(1,17): for i,d in enumerate(DAYMAP[w]): dayno=(w-1)*5+i+1; datestr=CAL[w-1]['days'][i]`
- `render_plan(day, prev_day, next_day)`：`day['tag']` 取 TECH 模板；`track==0` 走基本功分支，否则 `render_tab` + `practice_detail` + sheet_note
- `main()`：遍历 DAYS 写 `phase_{PHASE_OF[week]}/week_{week}/day{dayno}_{date}/PLAN.md`

### gen_rumb_docs.py 现有结构
- `from gen_rumb_plans import DAYS, PHASE_OF, PHASE_TITLE, MILESTONE, TRACK_NAME, OUT, META`
- `WEEK_THEME`（1-16）、`PHASE_GOAL`（1-3）、`PHASE_EXIT`（1-3）
- `week_table(week)`、`main()` 生成 README/TARGET/GENERATED_WITH + phase README + week README/TASKS

### gen_rumb_sheets.py
- `from gen_rumb_plans import DAYS, META, OUT, PHASE_OF, TRACK_NAME`
- 遍历 DAYS，`track==0` 跳过；曲目天切 gp5 + （--pdf）渲染 pdf
- **基本功天（track 0）会自动跳过，无需改它**，只要 DAYS 结构对，重跑即可

### rumb_data.json 关键字段
- `meta`: bpm=145, measures=132, tuning=[40,45,50,55,59,64]（E2..E4 标准调弦）
- `markers`: Solo A(m1) / Verse A(m13) / Chorus(m35) / Solo B(m51) / Verse B(m59) / Solo C(m77) / Chorus(m109) / Solo D(m125)
- `tracks.{1=Solo,2=Rhythm1,3=Rhythm2,4=Guitar3 Clean}.measures`：`{measure_no: {beats:[{notes:[{string,fret,fx?}], units}]}}`，`units=16`=四分音符
- `calendar`: `[{week, days:[5 dates]}]`（旧 16 周，本次改为在生成器内计算，不读它）

### 曲目实际技巧/节奏分布（已从数据提取）
- fx 出现次数：hammer/击弦 181、slide/滑音 37、pm/闷音 31、letRing/延音 11、harmonic/泛音 6、tremolo/震音拨 1；bend/vibrato = 0（**不设专门基本功天**）
- 节奏：4 分/8 分/附点 8 分 chug（节奏轨）、16 分/32 分跑动（Solo 快段）、分解琶音（Guitar3 Clean）
- 核心和声 = 强力和弦（全曲）

---

## 2. 目标产物结构

```
plan/plan_guitar_rumbling/
├── README.md / TARGET.md / GENERATED_WITH.md
├── phase_00/            ← 新增：基本功 W1-3（15 天，track=0，无 sheet）
│   └── week_01/02/03/ dayNN_DATE/PLAN.md
├── phase_01/            ← 曲目① W4-8
├── phase_02/            ← 曲目② W9-14
└── phase_03/            ← 曲目③ W15-18
```

每个曲目 day 的 PLAN.md 新增「本段技巧 / 节奏型」注解块，带相对跳转链接：

```md
### 本段运用的技巧 / 节奏型（先回基本功复习再弹）

- 闷音 → [去复习：闷音（palm mute）](../../../phase_00/week_02/day07_YYYY-MM-DD/PLAN.md)
- 击弦 → [去复习：击弦（hammer-on）](../../../phase_00/week_02/day08_YYYY-MM-DD/PLAN.md)
- 8 分音符 chug → [去复习：4/8 分强力和弦节奏](../../../phase_00/week_01/day05_YYYY-MM-DD/PLAN.md)
```

链接目标路径**由生成器动态计算**（知道当天目录与基本功天目录的相对路径），不手写日期。

---

## 3. 基本功目录（Phase 0，15 天，含稳定 slug）

| 天 | slug | 标题 | TAG | 覆盖需求 |
|---|---|---|---|---|
| W1-1 | `fund-posture` | 持琴与坐姿 | `hold`（复用） | 一切前提 |
| W1-2 | `fund-alt-picking` | 右手交替拨弦 | `pick`（复用） | 全部拨弦/快音 |
| W1-3 | `fund-fretting` | 左手按弦与爬格 | `fret`（复用） | 一切按弦 |
| W1-4 | `fund-power-chord` | 强力和弦 E5/A5 | `power`（复用） | 全曲核心和声 |
| W1-5 | `fund-chug-4-8` | 4 分/8 分强力和弦节奏 | `rhythm`（微调） | 节奏轨基本 chug |
| W2-1 | `fund-palm-mute` | 闷音（8 分 chug） | `mute`（新增） | Verse/Chorus 主节奏 |
| W2-2 | `fund-dotted-8` | 附点 8 分节奏型 | `dotted`（新增） | 节奏轨附点 chug |
| W2-3 | `fund-hammer-on` | 击弦 | `hammer`（新增） | Solo 跑句+Rhythm 填充 |
| W2-4 | `fund-pull-off` | 勾弦 + 击勾组合 | `pulloff`（新增） | 击弦下行动作（可选） |
| W2-5 | `fund-slide` | 滑音 | `slide`（新增） | Solo |
| W3-1 | `fund-harmonic` | 泛音（自然泛音） | `harmonic`（新增） | Solo m5/7/53 |
| W3-2 | `fund-let-ring` | 延音 | `letring`（新增） | Solo D + Chorus |
| W3-3 | `fund-tremolo` | 震音拨（快速交替拨） | `tremolo`（新增） | Solo C m77 |
| W3-4 | `fund-fast-runs` | 16 分/32 分快速跑动 | `speed`（微调） | Solo 快段提速 |
| W3-5 | `fund-arpeggio` | Clean 分解和弦/琶音 | `clean`（微调） | Guitar3 Clean m97-108 |

新增 TAG 模板（8 个）：`mute / dotted / hammer / pulloff / slide / harmonic / letring / tremolo`，每个照现有 TECH 格式写 title/check/tips/steps/traps/keep。微调 `rhythm`（强调 4/8 分 chug 与闷音）、`speed`（强调 16/32 分跑动提速）、`clean`（强调琶音）。

---

## 4. 曲目段落 → 技巧/节奏映射（数据驱动）

新写 `section_techs(track_no, a, b)`，扫描该日 `a..b` 小节，自动收集：

- **技巧（fx → slug）**：`pm→fund-palm-mute`、`hammer→fund-hammer-on`、`slide→fund-slide`、`harmonic→fund-harmonic`、`letRing→fund-let-ring`、`tremolo→fund-tremolo`
- **节奏（units → slug）**：`4→fund-chug-4-8`（4 分）、`2→fund-chug-4-8`（8 分）、`3.0→fund-dotted-8`（附点 8 分）、`1 / 0.5→fund-fast-runs`（16/32 分）
- **声部/和声**：track==4 → `fund-arpeggio`；检测到纯五度双音（复用现有 `power_chord()`）→ `fund-power-chord`

返回去重、按固定顺序的 `[(中文标签, slug), ...]`，在 `render_plan()` 曲目分支渲染成上面的链接块。

---

## 5. 分步执行

> 每步独立可跑、跑完即可验收。建议严格按顺序，一步一确认。

### Step 1 · 日历（90 天，从 12-23 连续 5 天块）
- 文件：`gen_rumb_plans.py`
- 改动：
  - 加 `from datetime import date, timedelta`
  - 加 `START = date(2026,12,23)`、`N_WEEKS = 18`
  - 加 `build_calendar()`：生成 18 周 × 连续 5 天，返回 `[{week, days:[5 个 'YYYY-MM-DD']}]`
  - `DAYS` 循环改为 `range(1, N_WEEKS+1)`，日期取自 `build_calendar()`，**不再读 `DATA['calendar']`**
- 验收：`python -c "import gen_rumb_plans as g; print([d['date'] for d in g.DAYS[:6]]); print(g.DAYS[-1]['date'])"` 应看到 12-23~12-28 开头、90 天末为 2027-02-XX。

### Step 2 · 基本功目录 + 技巧映射 + 注入注解
- 文件：`gen_rumb_plans.py`
- 改动：
  1. 加 `FUNDAMENTALS`（第 3 节 15 项，含 slug/tag/title，按 W1..W3 顺序）
  2. `TECH` 增加 8 个新模板，微调 `rhythm/speed/clean`
  3. 写 `section_techs(track_no, a, b)` 数据驱动函数
  4. 写 `slug_link(slug, label, cur_day)`：根据当前 day 的 `phase/week/dayno` 与 FUNDAMENTALS 里 slug→(week,dayno,date) 反查，算出相对路径 `../../../phase_00/week_XX/dayYY_DATE/PLAN.md`
  5. `render_plan()` 曲目分支注入注解块（放在「本日精练清单」之后）
- 验收：`python -c "import gen_rumb_plans as g; print(g.section_techs(2,13,16))"` 输出 Verse A 段的技巧+节奏 slug 列表，符合预期。

### Step 3 · 重写 DAYMAP / phase / milestone（18 周）
- 文件：`gen_rumb_plans.py`
- 改动：
  - `DAYMAP` 1-3 = 基本功天（`seg(0,0,0, title, tag)` 形式，tag 用 FUNDAMENTALS 的 tag，title 用其标题）
  - `DAYMAP` 4-18 = 原 16 周内容压缩为 15 周（映射见下）
  - 更新 `PHASE_OF`（`0 if w<=3 else 1 if w<=8 else 2 if w<=14 else 3`）、`PHASE_TITLE`（加 Phase 0）、`MILESTONE`（week→M 编号按新周次重映射）、`week_of`（保持 `(dayno-1)//5+1` 即可）
- 周主题映射（原 16 周 → 新 18 周）：
  - **新 W4-8（Phase1）= 原 W1-5**：Solo A + Verse A → M1 验收
  - **新 W9-14（Phase2）= 原 W6-11**：Solo B/C + Verse B + Chorus Rhythm2 → M2/M3 验收
  - **新 W15-18（Phase3）= 原 W12-16 压缩**：W15=原W12(Clean→M4)、W16=原W13(Solo D+全曲串联)、W17=原W14+W15 合并(提速+合奏)、W18=原W16(录音→M5)
- 里程碑时间点（用于 TARGET/README）：M1=W8 末、M2=W11 末、M3=W14 末、M4=W15 末、M5=W18 末
- 验收：`python -c "import gen_rumb_plans as g; print(len(g.DAYS)); print(set(d['week'] for d in g.DAYS))"` → 90 天、周次 1..18。

### Step 4 · 更新文档生成器
- 文件：`gen_rumb_docs.py`
- 改动：
  - 新增 `phase_00` 输出（基本功 3 周的 README/week README/TASKS）
  - `WEEK_THEME` 扩到 18 周（W1-3 基本功主题，W4-18 曲目主题）
  - `PHASE_GOAL`/`PHASE_EXIT` 加 Phase 0，其余 3 阶段文字更新
  - README：日期改 2026-12-23 起、总周期 18 周、阶段表加 Phase 00、目录树加 phase_00、里程碑时间更新
  - TARGET：里程碑 M1..M5 时间更新、结构说明加「先基本功后曲目」
  - GENERATED_WITH：结构描述改「4 阶段 × 18 周 × 5 天 = 90 天」
- 验收：跑完后 README.md 的「阶段总览」出现 Phase 00 与 12-23 起始日期。

### Step 5 · 清理旧产物 + 重新生成 + 校验
- 命令（在 `/Users/infinity/Documents/a_future/tools/music/work` 下）：
  ```
  # 1) 删除旧生成物（旧的 phase_01/02/03 旧日期文件夹 + 顶层三文档）
  #    先 git status 确认，再删：
  cd /Users/infinity/Documents/a_future
  rm -rf plan/plan_guitar_rumbling/phase_01 plan/plan_guitar_rumbling/phase_02 plan/plan_guitar_rumbling/phase_03
  rm -f  plan/plan_guitar_rumbling/README.md plan/plan_guitar_rumbling/TARGET.md plan/plan_guitar_rumbling/GENERATED_WITH.md
  # 2) 重新生成
  cd tools/music/work
  uv run python gen_rumb_plans.py
  uv run python gen_rumb_docs.py
  uv run --with PyGuitarPro python gen_rumb_sheets.py --pdf
  ```
- 验收：
  1. 抽查 1 个基本功天（phase_00/week_01/day01_...）→ 无谱面、无 sheet、标题正确
  2. 抽查 1 个曲目天 → 有「本段技巧/节奏型」注解 + 相对跳转链接可点通
  3. 顶层 README 日期/阶段正确；`git status` 只出现新目录与改动，无残留旧日期目录

---

## 6. 关键校验命令备忘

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

## 7. 验收标准（全部满足才算完成）

1. 90 个 PLAN.md，日期 2026-12-23 起连续 90 天。
2. phase_00 有 15 个基本功天（track=0，无 sheet），覆盖第 3 节全部 slug。
3. 每个曲目天 PLAN.md 含「本段技巧/节奏型」注解，且每个技巧/节奏有可点击的跳转链接指向对应基本功天。
4. 顶层 README/TARGET/GENERATED_WITH 的日期、阶段、里程碑与 18 周结构一致。
5. 旧日期目录已清理，`git status` 无残留。
6. 分谱（sheet.gp5/pdf）对曲目天正常生成、基本功天正确跳过。
