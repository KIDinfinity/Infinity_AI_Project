# 钢琴重构 Step 3 · 18 周 DAYMAP + 阶段 + 里程碑 + render_plan

> 这是钢琴重构的**第 3 步**。仍只改 `gen_piano_plans.py`。
> **前置**：Step 1（日历/目录）+ Step 2（FUNDAMENTALS/TECH/映射）已完成。本文件自包含，DAYMAP 已给全表，照抄即可。

---

## 已确认决策（勿重复确认）

- 总周期 18 周 × 5 天 = 90 天；Day 1 = 2026-12-23。
- 结构：3 周基本功（Phase 0，W1-3）+ 15 周曲目（Phase 1/2/3，W4-18）。

## 关键事实

- 谱面共 **106 小节**，分 5 页，页边界：**页1 m1-31、页2 m32-55、页3 m56-79、页4 m80-99、页5 m100-106**。
- `seg(hand, a, b, title, tag)`：`hand ∈ {0,'rh','lh','both'}`；`hand==0` 表示基本功日（a=b=0，无谱面）；曲目日 hand 标声部（rh=右手、lh=左手、both=双手）。
- 里程碑：**M1=W8末 右手全曲、M2=W13末 双手慢速全曲、M3=W16末 原速全曲、M4=W18末 成品录制**。
- 阶段划分：`PHASE_OF = {w: 0 if w<=3 else 1 if w<=8 else 2 if w<=14 else 3}`；`PHASE_TITLE = {0:'基本功',1:'右手旋律',2:'双手合奏',3:'提速与表现'}`。

---

## 1. DAYMAP（18 周，照抄）

### Phase 0（W1-3）：15 个基本功日
用 `seg(0,0,0, FUND_INDEX[slug].title, fund['tag'])` 按 Step 2 的 FUNDAMENTALS 顺序填（W1-1..W3-5 已对应）。

### Phase 1（W4-8）：右手旋律 → M1

| 天 | hand | 小节 | tag | 标题 |
|---|---|---|---|---|
| W4-1 | rh | 1-8 | rh-melody | 第1页 1-2行 右手慢练 |
| W4-2 | rh | 9-16 | rh-melody | 第1页 3-4行 右手慢练 |
| W4-3 | rh | 17-24 | rh-melody | 第1页 5-6行 右手慢练 |
| W4-4 | rh | 25-31 | rh-melody | 第1页 7-8行 右手慢练 |
| W4-5 | rh | 1-31 | assemble | 第1页 全页右手串联 |
| W5-1 | rh | 32-39 | rh-melody | 第2页 1-2行 右手慢练 |
| W5-2 | rh | 40-47 | rh-melody | 第2页 3-4行 右手慢练 |
| W5-3 | rh | 48-55 | rh-melody | 第2页 全页右手串联 |
| W5-4 | rh | 56-63 | rh-melody | 第3页 1-2行 右手慢练 |
| W5-5 | rh | 64-79 | rh-melody | 第3页 3-4行 右手慢练 |
| W6-1 | rh | 80-91 | rh-melody | 第4页 1-3行 右手慢练 |
| W6-2 | rh | 92-99 | rh-melody | 第4页 全页右手串联 |
| W6-3 | rh | 100-106 | rh-melody | 第5页 右手慢练 |
| W6-4 | rh | 1-79 | assemble | 第1-3页 右手串联 |
| W6-5 | rh | 80-106 | assemble | 第4-5页 右手串联 |
| W7-1 | rh | 1-55 | assemble | 右手分段复习 1-2页 |
| W7-2 | rh | 56-106 | assemble | 右手分段复习 3-5页 |
| W7-3 | rh | 1-106 | assemble | 全曲右手慢速串联 |
| W7-4 | rh | 1-106 | rh-melody | 卡点专项慢练 |
| W7-5 | rh | 1-106 | assemble | 全曲右手完整串联 |
| W8-1 | rh | 1-106 | rh-melody | 右手难点打磨 |
| W8-2 | rh | 1-106 | assemble | 全曲右手慢速 |
| W8-3 | rh | 1-106 | speed | 全曲右手中速 |
| W8-4 | rh | 1-106 | assemble | M1验收：右手全曲演奏 |
| W8-5 | rh | 1-106 | record | M1录音 + 复盘 |

### Phase 2（W9-13）：左手 + 双手 → M2

| 天 | hand | 小节 | tag | 标题 |
|---|---|---|---|---|
| W9-1 | lh | 1-31 | lh-accomp | 左手伴奏型 第1页 |
| W9-2 | lh | 32-55 | lh-accomp | 左手伴奏型 第2页 |
| W9-3 | both | 1-16 | both-hands | 第1页 1-2行 双手极慢合 |
| W9-4 | both | 17-31 | both-hands | 第1页 3-4行 双手极慢合 |
| W9-5 | both | 1-31 | both-hands | 第1页 双手慢速串联 |
| W10-1 | both | 32-39 | both-hands | 第2页 1-2行 双手极慢合 |
| W10-2 | both | 40-47 | both-hands | 第2页 3-4行 双手极慢合 |
| W10-3 | both | 48-55 | both-hands | 第2页 全页双手串联 |
| W10-4 | both | 56-63 | both-hands | 第3页 1-2行 双手极慢合 |
| W10-5 | both | 64-79 | both-hands | 第3页 3-4行 双手极慢合 |
| W11-1 | both | 80-91 | both-hands | 第4页 1-3行 双手极慢合 |
| W11-2 | both | 92-99 | both-hands | 第4页 全页双手串联 |
| W11-3 | both | 100-106 | both-hands | 第5页 双手极慢合 |
| W11-4 | both | 1-55 | assemble | 第1-2页 双手串联 |
| W11-5 | both | 56-106 | assemble | 第3-5页 双手串联 |
| W12-1 | both | 1-55 | assemble | 双手慢速 前半 |
| W12-2 | both | 56-106 | assemble | 双手慢速 后半 |
| W12-3 | both | 1-106 | assemble | 全曲双手慢速串联 |
| W12-4 | both | 1-106 | both-hands | 卡点专项慢练 |
| W12-5 | both | 1-106 | assemble | 全曲双手完整串联 |
| W13-1 | both | 1-106 | both-hands | 双手难点打磨 |
| W13-2 | both | 1-106 | assemble | 全曲双手慢速 |
| W13-3 | both | 1-106 | speed | 全曲双手中速 |
| W13-4 | both | 1-106 | assemble | M2验收：双手慢速全曲 |
| W13-5 | both | 1-106 | record | M2录音 + 复盘 |

### Phase 3（W14-18）：提速 / 原速 / 表现 / 录制 → M3/M4

| 天 | hand | 小节 | tag | 标题 |
|---|---|---|---|---|
| W14-1 | both | 1-31 | speed | 第1页 提速 |
| W14-2 | both | 32-55 | speed | 第2页 提速 |
| W14-3 | both | 56-79 | speed | 第3页 提速 |
| W14-4 | both | 80-99 | speed | 第4页 提速 |
| W14-5 | both | 100-106 | speed | 第5页 提速 |
| W15-1 | both | 1-55 | speed | 前半 原速 |
| W15-2 | both | 56-106 | speed | 后半 原速 |
| W15-3 | both | 1-106 | assemble | 全曲 80% 原速串联 |
| W15-4 | both | 1-106 | speed | 难点段 原速打磨 |
| W15-5 | both | 1-106 | assemble | 全曲原速串联 |
| W16-1 | both | 1-106 | speed | 全曲原速慢校 |
| W16-2 | both | 1-106 | assemble | 全曲原速完整 |
| W16-3 | both | 1-106 | express | 力度细节打磨 |
| W16-4 | both | 1-106 | assemble | M3验收：原速全曲 |
| W16-5 | both | 1-106 | record | M3录音 + 复盘 |
| W17-1 | both | 1-55 | express | 强弱 + 前半 |
| W17-2 | both | 56-106 | express | 强弱 + 后半 |
| W17-3 | both | 1-106 | express | 踏板 + 全曲 |
| W17-4 | both | 1-106 | express | 全曲带表现力演奏 |
| W17-5 | both | 1-106 | record | 录音自评 |
| W18-1 | both | 1-106 | express | 精练 + 细节打磨 |
| W18-2 | both | 1-106 | assemble | 模拟演奏 ×3 遍 |
| W18-3 | both | 1-106 | express | 薄弱环节专项补强 |
| W18-4 | both | 1-106 | record | 试录 + 听回放调整 |
| W18-5 | both | 1-106 | record | M4验收：正式录制 + 复盘 |

> 共 15 + 25 + 25 + 25 = 90 天。小节范围即切分谱的 `[start,end]`。

## 2. MILESTONE（week → (M 编号, 描述)）

```python
MILESTONE = {
    8:  ("M1", "右手完整演奏全曲"),
    13: ("M2", "双手慢速合奏全曲"),
    16: ("M3", "原速完整演奏全曲"),
    18: ("M4", "最终成品录制 + 复盘"),
}
```

## 3. render_plan（完整渲染）

分两条分支：

- **基本功日（hand==0）**：无谱面、无小节。渲染 `TECH[fund.tag]` 的 title/check/tips/steps/traps/keep（照 `gen_rumb_plans.py` 基本功分支）。
- **曲目日**：渲染
  1. 标题行 `# Day {NN} · {date} · Week {WW} · {title}`。
  2. `TECH[tag]` 模板（check/tips/steps/traps/keep）。
  3. **本日精练清单**：列出 `a..b` 小节的音名（右手 `D5·A5·G5` ｜ 左手 `C3·E3·G3`，用 `pitch_label()` 转降/升号）。
  4. **本段运用的基本功（先回基本功复习再弹）**：`section_techs()` 结果渲染成跳转链接块（见 Step 2 目标产物示例）。
  5. **本日谱子**：`- sheet/sheet.musicxml（第X–Y小节）` + `- sheet/sheet.mid`。
  6. 完成记录占位（实际用时 / 完成度 / 难点记录 / 明日重点）。

并把每个曲目日的 `a..b` 写进 `MAP_FILE`（`piano_day_measure_map.json`，key=day_no，value=[a,b]）；基本功日不写入。

---

## 本步验收

```bash
cd /Users/infinity/Documents/a_future/tools/music/work
uv run python gen_piano_plans.py
uv run python -c "import gen_piano_plans as g; print(len(g.DAYS)); print(set(d['week'] for d in g.DAYS)); print(len(g.MILESTONE))"
```

→ `90`；周次 `1..18`；里程碑 4 条。

再抽查渲染：

```bash
uv run python -c "from gen_piano_plans import DAYS, render_plan; print(render_plan(DAYS[0], None, DAYS[1])[:800])"   # 基本功日
uv run python -c "from gen_piano_plans import DAYS, render_plan; print(render_plan(DAYS[18], DAYS[17], DAYS[19])[:1500])" # 曲目日（day19 = W4-4）
```

曲目日输出应含「本段运用的基本功」链接块 + 「本日谱子」的 sheet 引用；基本功日无谱面。

---

## 下一步

完成并确认后，进入 Step 4（文档生成器 `gen_piano_docs.py`）。
