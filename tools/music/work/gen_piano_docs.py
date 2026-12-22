"""Generate root/phase/week docs for plan_piano (after day PLANs are generated)."""
import os
from gen_piano_plans import DAYS, PHASE_OF, PHASE_TITLE, MILESTONE, OUT, META, milestone_for

WEEK_THEME = {
    1: '基本功：坐姿手型 / 键盘定位与中央C / 五线谱识谱 / 音符时值与节拍器 / 五指位与指法',
    2: '基本功：C大调音阶 / 哈农基础 / 三和弦 / 分解和弦 / 琶音',
    3: '基本功：附点节奏 / 延音踏板 / 双手协调 / 力度控制 / 乐句与呼吸',
    4: '右手旋律：第1页（m1-31）慢练 + 全页串联',
    5: '右手旋律：第2-3页（m32-79）慢练',
    6: '右手旋律：第4-5页（m80-106）+ 全曲右手串联',
    7: '右手旋律：全曲分段复习 + 完整串联',
    8: '右手旋律：难点打磨 + 中速 → M1 验收',
    9: '左手伴奏型：第1-2页 + 双手合奏 第1页（m1-31）',
    10: '双手合奏：第2-3页（m32-79）',
    11: '双手合奏：第4-5页（m80-106）+ 全曲双手串联',
    12: '双手合奏：全曲慢速串联',
    13: '双手合奏：难点打磨 + 中速 → M2 验收',
    14: '提速：全曲分页提速',
    15: '提速：全曲原速串联',
    16: '提速：原速慢校 + 力度细节 → M3 验收',
    17: '表现：强弱 / 踏板 / 表现力打磨',
    18: '表现：精练 + 模拟演奏 → M4 正式录制',
}

PHASE_GOAL = {
    0: '打好 15 项基本功（坐姿手型/键盘定位/识谱/节奏/手指独立性/音阶/和弦/踏板/双手协调/力度/乐句），为曲目弹奏建立扎实地基。',
    1: '右手旋律：全曲（m1-106）右手完整弹下，指法固定、音准节奏干净，达成 M1。',
    2: '双手合奏：左手伴奏型 + 双手极慢合，全曲双手慢速完整弹下，达成 M2。',
    3: '提速与表现：全曲提速到原速，力度/踏板/乐句打磨，录制成品，达成 M3/M4。',
}

PHASE_EXIT = {
    0: 'P0（第 3 周末）：15 项基本功全部达标，能正确视奏 + 固定手型指法。',
    1: 'M1（第 8 周末）：右手完整演奏全曲（m1-106），不断不错。',
    2: 'M2（第 13 周末）：双手慢速合奏全曲，不断不错。',
    3: 'M3/M4（第 16 / 18 周末）：原速完整演奏全曲，并录制成品。',
}


def week_table(week):
    rows = []
    for d in DAYS:
        if d['week'] != week:
            continue
        rows.append(f"| Day{d['dayno']:02d} | {d['date']} | {d['title']} |")
    return '\n'.join(rows)


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        f.write(content)


def main():
    title = META['title']
    # root README
    readme = f'''# plan_piano — 钢琴「{title}」18 周学习计划

- **曲目**：{title}（抒情曲，无硬性 BPM）
- **乐器**：钢琴
- **起点水平**：零基础
- **每日投入**：60 分钟
- **每周练习**：5 天（连续，含周末）
- **总周期**：18 周（90 天，约 4.5 个月）
- **起始日期**：2026-12-23（周三）
- **目标**：能完整演奏《{title}》并录制成品

## 谱面来源

- 结构化总谱：`tools/music/work/structure.json`（106 小节，右手旋律 + 左手伴奏）
- 分页边界：页1 m1-31、页2 m32-55、页3 m56-79、页4 m80-99、页5 m100-106

## 阶段总览

| Phase | 周次 | 日期范围 | 主题 |
| --- | --- | --- | --- |
| Phase 00 | Week 01–03 | 12-23 → 01-06 | 基本功 15 项 |
| Phase 01 | Week 04–08 | 01-07 → 01-31 | 右手旋律（m1-106） |
| Phase 02 | Week 09–13 | 02-01 → 02-25 | 双手合奏（慢速全曲） |
| Phase 03 | Week 14–18 | 02-26 → 03-22 | 提速与表现 + 成品录制 |

## 里程碑

| 里程碑 | 时间 | 验收标准 |
| --- | --- | --- |
| M1 | Week 08 末 (01-31) | 右手完整演奏全曲 |
| M2 | Week 13 末 (02-25) | 双手慢速合奏全曲 |
| M3 | Week 16 末 (03-12) | 原速完整演奏全曲 |
| M4 | Week 18 末 (03-22) | 最终成品录制 + 复盘 |

## 目录结构

```
plan_piano/
├── README.md              ← 本文件
├── TARGET.md              ← 目标蓝图（里程碑）
├── GENERATED_WITH.md      ← 生成记录
├── phase_00/              ← 基本功 15 项（W1-3）
│   └── week_01/ … week_03/
│       ├── README.md
│       ├── TASKS.md
│       └── dayNN_DATE/
│           └── PLAN.md          ← 当天计划（基本功，无谱面）
├── phase_01/              ← 右手旋律（W4-8）
│   └── week_04/ … week_08/
│       ├── README.md
│       ├── TASKS.md
│       └── dayNN_DATE/
│           ├── PLAN.md          ← 当天计划（含逐小节音名 + 基本功回链）
│           └── sheet/
│               ├── sheet.musicxml
│               └── sheet.mid
├── phase_02/              ← 双手合奏（W9-13）
└── phase_03/              ← 提速与表现（W14-18）
```

## 每日谱面

每个曲目 day 的「第 9 节」标注当日小节区间，并配有独立分谱（与 PLAN.md 同级）：
- `dayNN_DATE/sheet/sheet.musicxml` — 当日段落五线谱（可用 MuseScore 打开、调速、播放）
- `dayNN_DATE/sheet/sheet.mid` — 同段 MIDI

对照 `tools/music/work/structure.json` 或原谱核对时，以原谱为准。
'''
    write(f'{OUT}/README.md', readme)

    # TARGET.md
    target = f'''# TARGET — 钢琴「{title}」目标蓝图

## 最终目标（18 周后）

- ✅ 能完整演奏《{title}》，右手旋律清晰、左手伴奏稳定
- ✅ 手型 / 指法固定，音准、节奏干净
- ✅ 力度 / 踏板 / 乐句有表现力
- ✅ 录制完整成品（音频/视频）

## 里程碑

| 里程碑 | 时间 | 验收标准 |
| --- | --- | --- |
| M1 | Week 08 末 (01-31) | 右手完整演奏全曲（m1-106），不断不错 |
| M2 | Week 13 末 (02-25) | 双手慢速合奏全曲，不断不错 |
| M3 | Week 16 末 (03-12) | 原速完整演奏全曲，节奏稳 |
| M4 | Week 18 末 (03-22) | 最终成品录制 + 复盘 |

## 每日练习结构（60 分钟）

| 时间段 | 时长 | 内容 |
| --- | --- | --- |
| 热身 | 5 min | 手腕/手指放松 + 五指位慢弹 |
| 主练 | 35 min | 当日核心任务（分段精练） |
| 复习 | 15 min | 复习已学段落，保持手感 |
| 总结 | 5 min | 记录进度、难点、明日重点 |

## 核心原则

1. **先基本功后曲目**：前 3 周打 15 项基本功地基，再进入曲目
2. **慢就是快**：所有新段落从极慢速开始，准确优先于速度
3. **分段攻克**：每天只聚焦一小段精练，不贪多
4. **先分手后合手**：右手旋律 → 左手伴奏 → 双手极慢合
5. **曲目日回链基本功**：弹段落前先回对应的基本功天复习
6. **录音自检**：每周至少录音一次，客观评估进度
7. **锚点一致**：每天都能回答「今天练的与最终成品目标的关系」
'''
    write(f'{OUT}/TARGET.md', target)

    # GENERATED_WITH.md
    gw = f'''# GENERATED_WITH — 本 plan 的生成与落地记录

> 记录「钢琴 {title} 18 周学习计划」从生成到落地用了哪些东西，方便复现或迁移到下一首曲子。

## 1. 规划方式
- 拆解原则：目标分细化（4 里程碑 M1–M4）、循序渐进（基本功 → 右手 → 双手 → 提速 → 录音）、每天只做一件事、每个 day 写清与最终目标的关系
- 结构：4 阶段 × 18 周 × 5 天 = 90 天，3 周基本功 + 15 周曲目

## 2. 用到的数据
- `tools/music/work/structure.json` — 全曲结构化数据（106 小节，右手/左手逐音符 pitch/midi/duration）

## 3. 用到的工具 / 脚本
| 工具/脚本 | 作用 | 状态 |
| --- | --- | --- |
| `tools/music/work/gen_piano_plans.py` | 读 structure.json → 渲染 90 个 PLAN.md（含逐小节音名 + 基本功回链）+ 写 piano_day_measure_map.json | 已用 |
| `tools/music/work/gen_piano_docs.py` | 生成 README/TARGET/GENERATED_WITH/phase/week 文档 | 已用 |
| `tools/music/score/04_gen_day_sheets.py` | music21 切分全谱 → 每个曲目 day 的 sheet.musicxml + sheet.mid | 已用 |

## 4. 用到的 agent / skill
- 无（规划与脚本编写由主对话完成）

## 5. 外部依赖 / 环境
- Python + `music21`（`uv run --with music21`）— 切分谱面
- 标准库 json / os / datetime — 数据结构、日历

## 6. 关键产物
- `tools/music/work/piano_day_measure_map.json` — day 号 → 小节区间映射（75 个曲目日）
- `tools/music/work/gen_piano_plans.py` — 计划生成脚本（可复现/可改 DAYMAP 后重跑）
- `tools/music/work/gen_piano_docs.py` — 文档生成脚本
- 90 个 `dayNN_DATE/PLAN.md` — 每天详细计划
- 75 个 `dayNN_DATE/sheet/sheet.musicxml` + `sheet.mid` — 每天专属分谱（基本功日无谱面）

## 7. 已知瑕疵
- 「本日精练清单」超过 6 小节时只列首尾几小节音名，其余小节需对照谱面逐小节认音。
- 谱面切分以 structure.json 的小节区间为准，最终以原谱核对。
'''
    write(f'{OUT}/GENERATED_WITH.md', gw)

    # phase README + week README/TASKS
    for phase in (0, 1, 2, 3):
        weeks = [w for w in range(1, 19) if PHASE_OF[w] == phase]
        wstart, wend = weeks[0], weeks[-1]
        ph = f'''# {PHASE_TITLE[phase]}

## 阶段目标

{PHASE_GOAL[phase]}

## 周次概览

| Week | 主题 |
| --- | --- |
''' + '\n'.join(f'| {w:02d} | {WEEK_THEME[w]} |' for w in weeks) + f'''

## 里程碑 / 出阶段条件

{PHASE_EXIT[phase]}

## 进出阶段判断

- 进入条件：上一阶段里程碑已勾掉（Phase 0 无前置）。
- 出阶段条件：本阶段对应里程碑全部可勾掉。
'''
        write(f'{OUT}/phase_{phase:02d}/README.md', ph)

        for w in weeks:
            days = [d for d in DAYS if d['week'] == w]
            first = days[0]['date']
            last = days[-1]['date']
            wr = f'''# Week {w:02d} · {WEEK_THEME[w]}（Phase {phase} · {first} → {last}）
'''
            write(f'{OUT}/phase_{phase:02d}/week_{w:02d}/README.md', wr)

            mk_id, mk_text = milestone_for(w)
            tasks = f'''# Week {w:02d} · TASKS

## 本周目标

{WEEK_THEME[w]}

## Day 概览

| Day | 日期 | 任务 |
| --- | --- | --- |
{week_table(w)}

## 本周里程碑

{mk_id} — {mk_text}
'''
            write(f'{OUT}/phase_{phase:02d}/week_{w:02d}/TASKS.md', tasks)

    print('docs generated')


if __name__ == '__main__':
    main()
