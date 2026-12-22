# GENERATED_WITH — 本 plan 的生成与落地记录

> 记录「钢琴 诀别书 18 周学习计划」从生成到落地用了哪些东西，方便复现或迁移到下一首曲子。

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
