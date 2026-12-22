# 重构计划 Step 2 · 基本功目录 + 技巧映射 + 注入注解

> 这是 `restructure_plan.md` 拆分后的**第 2 步**。仍只改 `gen_rumb_plans.py`。
> **前置**：Step 1（日历）已完成。本文件自包含，按它执行即可。

---

## 已确认决策（勿重复确认）

- 总周期：**18 周 × 5 天 = 90 天**；**Day 1 = 2026-12-23（周三）**
- 结构：**3 周基本功（Phase 0）+ 15 周曲目（Phase 1/2/3）**
- 「周」= **连续 5 个练习日（含周末）**

---

## 关键事实

### 目录与工具链
- 计划目录：`/Users/infinity/Documents/a_future/plan/plan_guitar_rumbling`
- 生成器：`/Users/infinity/Documents/a_future/tools/music/work/gen_rumb_plans.py`（本步改这里）
- 数据源：`/Users/infinity/Documents/a_future/tools/music/work/rumb_data.json`

### gen_rumb_plans.py 现有结构
- `META` / `TRACKS` / `CAL`（日历，Step 1 已改为 `build_calendar()` 动态生成）
- `TECH`：10 个练习模板 dict（hold/pick/fret/power/solo/rhythm/clean/assemble/speed/record），每个含 title/check/tips/steps/traps/keep
- `FX_LABEL`：fx key → 中文（pm=闷音、hammer=击弦、slide=滑音、harmonic=泛音、tremolo=震音拨、bend=推弦、letRing=延音…）
- `render_tab()` / `practice_detail()` / `describe_measure()` / `beat_label()` / `power_chord()`
- `DAYMAP`：`{week: [seg(...) x5]}`，`seg(track,a,b,title,tag)`；`track=0` 表示基本功日（无谱面）
- `render_plan(day, prev_day, next_day)`：`day['tag']` 取 TECH 模板；`track==0` 走基本功分支，否则 `render_tab` + `practice_detail` + sheet_note

### rumb_data.json 关键字段
- `tracks.{1=Solo,2=Rhythm1,3=Rhythm2,4=Guitar3 Clean}.measures`：`{measure_no: {beats:[{notes:[{string,fret,fx?}], units}]}}`，`units=16`=四分音符

---

## 目标产物（本步要实现的效果）

每个曲目 day 的 PLAN.md 新增「本段技巧 / 节奏型」注解块，带相对跳转链接：

```md
### 本段运用的技巧 / 节奏型（先回基本功复习再弹）

- 闷音 → [去复习：闷音（palm mute）](../../../phase_00/week_02/day07_YYYY-MM-DD/PLAN.md)
- 击弦 → [去复习：击弦（hammer-on）](../../../phase_00/week_02/day08_YYYY-MM-DD/PLAN.md)
- 8 分音符 chug → [去复习：4/8 分强力和弦节奏](../../../phase_00/week_01/day05_YYYY-MM-DD/PLAN.md)
```

链接目标路径**由生成器动态计算**（知道当天目录与基本功天目录的相对路径），不手写日期。

---

## 基本功目录（Phase 0，15 天，含稳定 slug）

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

新增 TAG 模板（8 个）：`mute / dotted / hammer / pulloff / slide / harmonic / letring / tremolo`，每个照现有 TECH 格式写 title/check/tips/steps/traps/keep。
微调 `rhythm`（强调 4/8 分 chug 与闷音）、`speed`（强调 16/32 分跑动提速）、`clean`（强调琶音）。

---

## 曲目段落 → 技巧/节奏映射（数据驱动）

新写 `section_techs(track_no, a, b)`，扫描该日 `a..b` 小节，自动收集：

- **技巧（fx → slug）**：`pm→fund-palm-mute`、`hammer→fund-hammer-on`、`slide→fund-slide`、`harmonic→fund-harmonic`、`letRing→fund-let-ring`、`tremolo→fund-tremolo`
- **节奏（units → slug）**：`4→fund-chug-4-8`（4 分）、`2→fund-chug-4-8`（8 分）、`3.0→fund-dotted-8`（附点 8 分）、`1 / 0.5→fund-fast-runs`（16/32 分）
- **声部/和声**：track==4 → `fund-arpeggio`；检测到纯五度双音（复用现有 `power_chord()`）→ `fund-power-chord`

返回去重、按固定顺序的 `[(中文标签, slug), ...]`，在 `render_plan()` 曲目分支渲染成上面的链接块。

---

## 本步改动

文件：`gen_rumb_plans.py`

1. 加 `FUNDAMENTALS`（上表 15 项，含 slug/tag/title，按 W1..W3 顺序，并记录每项所在周/天序号，供反查用）
2. `TECH` 增加 8 个新模板，微调 `rhythm/speed/clean`
3. 写 `section_techs(track_no, a, b)` 数据驱动函数（见上节映射）
4. 写 `slug_link(slug, label, cur_day)`：根据当前 day 的 `phase/week/dayno` 与 FUNDAMENTALS 里 slug→(week, dayno, date) 反查，算出相对路径 `../../../phase_00/week_XX/dayYY_DATE/PLAN.md`
5. `render_plan()` 曲目分支注入注解块（放在「本日精练清单」之后）

---

## 本步验收

```bash
cd /Users/infinity/Documents/a_future/tools/music/work
uv run python -c "import gen_rumb_plans as g; print(g.section_techs(2,13,16))"
```

输出 Verse A 段的技巧 + 节奏 slug 列表，符合预期（应含 power-chord、hammer 等，视数据而定）。

---

## 下一步

完成并确认后，进入 Step 3（重写 DAYMAP / phase / milestone，18 周）。
