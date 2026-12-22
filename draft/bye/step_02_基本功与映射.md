# 钢琴重构 Step 2 · 基本功目录 + 技巧模板 + 段落→基本功映射

> 这是钢琴重构的**第 2 步**。仍只改 `gen_piano_plans.py`。
> **前置**：Step 1（日历 + 目录骨架）已完成。本文件自包含。

---

## 已确认决策（勿重复确认）

- 总周期 18 周 × 5 天 = 90 天；Day 1 = 2026-12-23。
- 3 周基本功（Phase 0，15 天）+ 15 周曲目（Phase 1/2/3）。

## 目标产物（本步要实现的效果）

每个曲目日的 PLAN.md 里出现「本段运用的基本功（先回基本功复习再弹）」注解块，带相对跳转链接：

```md
### 本段运用的基本功（先回基本功复习再弹）

- 五线谱识谱 → [去复习：五线谱识谱](../../../phase_00/week_01/day03_2026-12-25/PLAN.md)
- 五指位与指法 → [去复习：五指位与指法](../../../phase_00/week_01/day05_2026-12-27/PLAN.md)
- 乐句与呼吸 → [去复习：乐句与呼吸](../../../phase_00/week_03/day15_2027-01-06/PLAN.md)
```

链接目标路径**由生成器动态计算**（知道当天目录与基本功天目录的相对路径），不手写日期。

---

## 关键事实

### 数据源（structure.json）音符字段
- `measures[i]['right_hand']` / `['left_hand']`，每条音符 `{pitch, midi, duration}`。
- `duration` 单位是**拍**：`1.0`=四分、`0.5`=八分、`0.75`=附点八分、`1.5`=附点四分、`2.0`=二分、`3.0`=附点二分、`4.0`=全音符、`0.25`=十六分。
- `pitch` 降号用 `-`（如 `B-3`），升号用 `#`（如 `F#4`）。

### 模板参照
- `tools/music/work/gen_rumb_plans.py` 的 `TECH` / `FUNDAMENTALS` / `FUND_INDEX` / `section_techs` / `slug_link` / `FX_LABEL` 结构。

---

## 1. 基本功目录（Phase 0，15 天，含稳定 slug）

| 天 | slug | 标题 | TAG |
|---|---|---|---|
| W1-1 | `fund-posture` | 坐姿与手型 | `posture` |
| W1-2 | `fund-keyboard` | 键盘定位与中央C | `keyboard` |
| W1-3 | `fund-staff` | 五线谱识谱 | `staff` |
| W1-4 | `fund-notevalue` | 音符时值与节拍器 | `notevalue` |
| W1-5 | `fund-fivefinger` | 五指位与指法 | `fivefinger` |
| W2-1 | `fund-scale` | C大调音阶 | `scale` |
| W2-2 | `fund-hanon` | 哈农基础 | `hanon` |
| W2-3 | `fund-triad` | 三和弦 | `triad` |
| W2-4 | `fund-broken` | 分解和弦 | `broken` |
| W2-5 | `fund-arpeggio` | 琶音 | `arpeggio` |
| W3-1 | `fund-dotted` | 附点节奏 | `dotted` |
| W3-2 | `fund-pedal` | 延音踏板 | `pedal` |
| W3-3 | `fund-handstogether` | 双手协调 | `handstogether` |
| W3-4 | `fund-dynamics` | 力度控制 | `dynamics` |
| W3-5 | `fund-phrasing` | 乐句与呼吸 | `phrasing` |

写 `FUNDAMENTALS`：15 项的 `list[dict(slug, title, tag, week, dayidx)]`（`dayidx` = 周内 1-5），并写 `FUND_INDEX = {slug: fund}` 反查。

## 2. 技巧模板 TECH（15 基本功 tag + 7 曲目 tag = 22 项）

每个 tag 一个 dict，字段照 `gen_rumb_plans.py` 的 TECH：`title / check / tips / steps / traps / keep`。

- **15 个基本功 tag**：`posture / keyboard / staff / notevalue / fivefinger / scale / hanon / triad / broken / arpeggio / dotted / pedal / handstogether / dynamics / phrasing`（title 用上表标题）。
- **7 个曲目 tag**：`rh-melody(右手旋律) / lh-accomp(左手伴奏) / both-hands(双手合奏) / assemble(全曲串联) / speed(提速) / record(录音) / express(表现力)`。

> 内容自己按钢琴语境写，格式对齐吉他。例如：
> ```python
> TECH = {
>   "fivefinger": dict(
>       title="五指位与指法",
>       check=["手型拱起、手腕平、坐姿端正",
>              "C-D-E-F-G 上下行各 3 遍无错（60bpm）",
>              "指法固定、不随意换指"],
>       tips=["慢就是快：先极慢把指法定死", "每个音听清、不糊"],
>       steps=["1. 右手 1-5 指放 C-D-E-F-G，逐音弹上下行",
>              "2. 节拍器 60bpm，上下行各 3 遍",
>              "3. 闭眼/不看键盘默弹一遍"],
>       traps=["手腕塌陷", "求快导致音糊", "指法每次不固定"],
>       keep=["每天 5 分钟温手型"]),
>   "rh-melody": dict(
>       title="右手旋律",
>       check=["本段右手慢速连续 3 遍无错音错拍",
>              "指法已用铅笔标注并固定",
>              "能默弹一遍（背谱）"],
>       tips=["先读谱标音名指法再弹", "2 小节一循环，不贪多"],
>       steps=["1. 只读谱：标音名与指法",
>              "2. 右手慢练（50-60bpm），错就停",
>              "3. 连弹 3 遍无错",
>              "4. 关节拍器默弹一遍"],
>       traps=["贪快上原速", "跳进音程弹错", "指法不固定"],
>       keep=["右手主线是全曲根基"]),
>   # ... 其余 20 项同理
> }
> ```

## 3. 段落 → 基本功映射

### 3a. 曲目 tag 默认映射 `TAG_FUNDS`（数据驱动）
```python
TAG_FUNDS = {
    "rh-melody":   ["staff", "notevalue", "fivefinger", "phrasing"],
    "lh-accomp":   ["triad", "broken", "handstogether"],
    "both-hands":  ["handstogether", "fivefinger", "pedal"],
    "assemble":    ["phrasing", "handstogether"],
    "speed":       ["fivefinger", "scale", "dotted"],
    "record":      ["dynamics", "phrasing", "pedal"],
    "express":     ["dynamics", "phrasing", "pedal"],
}
```

### 3b. 自动检测 `section_techs(hand, a, b, tag)`
扫描 `structure.json` 的 `a..b` 小节（1-based，取 `measures[a-1:b]`），自动补基本功 slug：
- 出现 `duration in {0.75, 1.5}` → 加 `fund-dotted`（附点节奏）。
- 出现 `duration == 0.25` → 加 `fund-fivefinger`（十六分快音）。
- 某小节 `left_hand` 同时有 **≥3 个音** → 加 `fund-triad` + `fund-broken`（柱式/分解和弦）。

返回值 = `TAG_FUNDS[tag]` 与自动检测结果**合并去重**（保序），每个 slug 带中文标签（查 `FUND_INDEX` 的 title）。

## 4. 跳转链接 `slug_link(slug)`

根据 `FUND_INDEX[slug]` 的 `week/dayidx/date`，算当前 day 目录到基本功天的相对路径 `../../../phase_00/week_{XX}/day{NN}_{date}/PLAN.md`。
（基本功天都在 phase_00，所以 `../../../` 固定即可；day/date 从 FUND_INDEX 反查。）

## 5. 音名转换 `pitch_label(pitch)`

`'B-3' → 'B♭3'`，`'#' → '♯'`，其余原样返回。用于「本日精练清单」显示音符名。

---

## 本步验收

```bash
cd /Users/infinity/Documents/a_future/tools/music/work
uv run python -c "import gen_piano_plans as g; print(len(g.FUNDAMENTALS), len(g.TECH)); print(g.section_techs('both', 32, 55, 'both-hands'))"
uv run python -c "import gen_piano_plans as g; print(g.pitch_label('B-3'), g.pitch_label('F#4'))"
```

→ `15 22`；`section_techs` 返回 `[('双手协调','fund-handstogether'),('五指位与指法','fund-fivefinger'),('延音踏板','fund-pedal'), ...]`（含自动检测补项）；`B♭3 F♯4`。

---

## 下一步

完成并确认后，进入 Step 3（18 周 DAYMAP + milestone + render_plan 完整渲染）。
