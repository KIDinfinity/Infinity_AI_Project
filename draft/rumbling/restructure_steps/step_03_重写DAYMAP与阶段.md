# 重构计划 Step 3 · 重写 DAYMAP / phase / milestone（18 周）

> 这是 `restructure_plan.md` 拆分后的**第 3 步**。仍只改 `gen_rumb_plans.py`。
> **前置**：Step 1（日历）+ Step 2（FUNDAMENTALS/技巧映射）已完成。本文件自包含。

---

## 已确认决策（勿重复确认）

- 总周期：**18 周 × 5 天 = 90 天**；**Day 1 = 2026-12-23（周三）**
- 结构：**3 周基本功（Phase 0，W1-3）+ 15 周曲目（Phase 1/2/3，W4-18）**
- 「周」= **连续 5 个练习日（含周末）**

---

## 关键事实

### 目录与工具链
- 计划目录：`/Users/infinity/Documents/a_future/plan/plan_guitar_rumbling`
- 生成器：`/Users/infinity/Documents/a_future/tools/music/work/gen_rumb_plans.py`（本步改这里）

### gen_rumb_plans.py 现有结构（本步改这些）
- `DAYMAP`：`{week: [seg(...) x5]}`，`seg(track,a,b,title,tag)`；`track=0` 表示基本功日（无谱面）
- `MILESTONE`：week → (M编号, 描述)
- `PHASE_OF`：week → phase（`1 if w<=5 else 2 if w<=11 else 3`）
- `PHASE_TITLE`：phase → 标题
- `week_of(dayno) = (dayno-1)//5 + 1`
- `DAYS` 扁平化循环（Step 1 已改为 `range(1, N_WEEKS+1)` + `build_calendar()`）

### rumb_data.json 关键字段
- `markers`: Solo A(m1) / Verse A(m13) / Chorus(m35) / Solo B(m51) / Verse B(m59) / Solo C(m77) / Chorus(m109) / Solo D(m125)

---

## 基本功目录（Step 2 已建的 FUNDAMENTALS，本步 DAYMAP 用它的 tag/title）

| 天 | slug | 标题 | TAG |
|---|---|---|---|
| W1-1 | `fund-posture` | 持琴与坐姿 | `hold` |
| W1-2 | `fund-alt-picking` | 右手交替拨弦 | `pick` |
| W1-3 | `fund-fretting` | 左手按弦与爬格 | `fret` |
| W1-4 | `fund-power-chord` | 强力和弦 E5/A5 | `power` |
| W1-5 | `fund-chug-4-8` | 4 分/8 分强力和弦节奏 | `rhythm` |
| W2-1 | `fund-palm-mute` | 闷音（8 分 chug） | `mute` |
| W2-2 | `fund-dotted-8` | 附点 8 分节奏型 | `dotted` |
| W2-3 | `fund-hammer-on` | 击弦 | `hammer` |
| W2-4 | `fund-pull-off` | 勾弦 + 击勾组合 | `pulloff` |
| W2-5 | `fund-slide` | 滑音 | `slide` |
| W3-1 | `fund-harmonic` | 泛音（自然泛音） | `harmonic` |
| W3-2 | `fund-let-ring` | 延音 | `letring` |
| W3-3 | `fund-tremolo` | 震音拨（快速交替拨） | `tremolo` |
| W3-4 | `fund-fast-runs` | 16 分/32 分快速跑动 | `speed` |
| W3-5 | `fund-arpeggio` | Clean 分解和弦/琶音 | `clean` |

---

## 本步改动

文件：`gen_rumb_plans.py`

1. `DAYMAP` 1-3 = 基本功天（`seg(0,0,0, title, tag)` 形式，tag 用 FUNDAMENTALS 的 tag，title 用其标题）
2. `DAYMAP` 4-18 = 原 16 周内容压缩为 15 周（映射见下）
3. 更新：
   - `PHASE_OF`：`0 if w<=3 else 1 if w<=8 else 2 if w<=14 else 3`
   - `PHASE_TITLE`：加 Phase 0
   - `MILESTONE`：week → M 编号按新周次重映射
   - `week_of`：保持 `(dayno-1)//5+1` 即可

### 周主题映射（原 16 周 → 新 18 周）
- **新 W4-8（Phase1）= 原 W1-5**：Solo A + Verse A → M1 验收
- **新 W9-14（Phase2）= 原 W6-11**：Solo B/C + Verse B + Chorus Rhythm2 → M2/M3 验收
- **新 W15-18（Phase3）= 原 W12-16 压缩**：
  - W15 = 原 W12（Clean → M4）
  - W16 = 原 W13（Solo D + 全曲串联）
  - W17 = 原 W14 + W15 合并（提速 + 合奏）
  - W18 = 原 W16（录音 → M5）

### 里程碑时间点（用于 TARGET/README）
- M1 = W8 末、M2 = W11 末、M3 = W14 末、M4 = W15 末、M5 = W18 末

---

## 本步验收

```bash
cd /Users/infinity/Documents/a_future/tools/music/work
uv run python -c "import gen_rumb_plans as g; print(len(g.DAYS)); print(set(d['week'] for d in g.DAYS))"
```

→ 90 天、周次 1..18。

---

## 下一步

完成并确认后，进入 Step 4（更新文档生成器 gen_rumb_docs.py）。
