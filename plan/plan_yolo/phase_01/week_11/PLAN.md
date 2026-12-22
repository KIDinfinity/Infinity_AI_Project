# Week 11 PLAN · 相机采集脚本标准化（Phase01 · 第3月 · 第3周）

## 0. 本周只做一件事

写一个标准化采集脚本：触发拍照（或手动拍照后批量导入）→ 按命名规范本地保存 → 接入 Week10 模板匹配做定位，同时把光源/支架调到能稳定出图的状态。

不碰：Q1 复盘文档（Week12）。本周只做脚本和硬件调试，不写复盘。

## 1. 资产锚点

- Q1 末【相机采集+模板定位】Demo 的核心模块（phase_01 week_11 README）。
- 本周之后多出来的东西：`src/visionlab/capture.py`（采集+命名+定位一体化脚本）+ 固定下来的光源/支架布置（拍照记录）。

## 2. 起点（前置确认）

```bash
cd ~/lab/vision-lab
poetry run pytest -q
ls data/templates/part_template.jpg   # 确认 Week10 模板还在
```

确认相机是否支持电脑触发：佳能80D 可通过 `gphoto2`（USB）远程触发并直接下载到电脑；富士 X100VI 若无可靠的 gphoto2/SDK 支持，则采用「手动按快门拍照 → SD 卡/Wi-Fi 导入电脑指定目录」的半自动方案，二者都满足本周「标准化保存+命名+定位」的验收目标。

```bash
# 若走 gphoto2 路线（Linux/部分 macOS 支持佳能 PTP 模式）
gphoto2 --auto-detect
```

## 3. 验收清单

- [ ] 明确本周采用的采集方式（gphoto2 自动触发 或 手动拍照+导入），记录在 `docs/notes/week11.md`，并说明选择原因
- [ ] `src/visionlab/capture.py` 能把一张新图片按命名规范 `part_<yyyyMMdd_HHmmss>_<seq>.jpg` 保存到 `data/captures/`，并写一条 json/csv 元数据记录（拍摄时间、文件名、光照备注）
- [ ] 保存后自动调用 Week10 的 `match_template`，输出该图中工件定位结果（位置+分数），追加到同一条元数据记录
- [ ] 连续采集 ≥10 张图（手动按 10 次快门或脚本循环拍摄 10 次），全部成功保存、命名唯一不冲突、定位成功率 ≥80%（≥8/10 张分数超过阈值）
- [ ] 光源/支架调整到位：固定光源角度/支架高度后拍摄的图片，同一工件在不同次拍摄中定位分数的标准差明显小于本周初随意摆放时的测试（脚本打印对比数字）
- [ ] `tests/test_capture.py` 覆盖命名规范函数（给定时间戳+序号生成的文件名格式正确且唯一）
- [ ] 已提交并推送（`data/captures/` 内容不提交，元数据汇总可提交一份 CSV 样例到 `docs/`）

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 60min | P0 | 确认采集方式（gphoto2 或手动导入）+ 跑通一次最小例子 |
| 工作日晚 ×1 | 75min | P0 | capture.py 命名规范 + 元数据记录 |
| 工作日晚 ×1 | 60min | P0 | 接入模板匹配定位 |
| 周末 ×1 | 90min | P0 | 光源/支架调试 + 连续 10 张采集验证 + 稳定性对比 |
| 周末 ×1 | 45min | P1 | 单测 + 笔记 + 推送 |

时间不足时最低保留：命名规范 + 元数据记录 + 接入模板匹配（光源/支架稳定性对比可以简化为定性描述，数字对比延后）。

## 5. 本周学习要点

- 命名规范要在一开始就包含「时间戳+序号」而不是单纯序号，避免多次运行脚本时文件名冲突、覆盖历史数据；时间戳精确到秒，同一秒内多张图再加序号兜底。
- 元数据（拍摄时间、光照条件、定位结果）单独存一份 CSV/JSON，比把信息塞进文件名更灵活，后续可以用 pandas 读出来做统计分析（Week12 复盘会用到）。
- gphoto2 的核心命令：`gphoto2 --capture-image-and-download --filename <path>`；如果设备不支持或驱动不稳定，不要在这上面死磕太久（TARGET.md 风险降级原则），手动拍照导入一样能完成本周目标。
- 定位「稳定性」的量化方式：固定工位连续拍 N 张，统计模板匹配分数的均值和标准差；标准差越小说明光照/角度越一致，是光源支架调试是否到位的直接证据。
- 资料：http://gphoto.org/doc/manual/ 、复用 Week10 的模板匹配文档。

## 6. 执行步骤

### Step 1 · 确认采集方式

```bash
gphoto2 --auto-detect   # 能识别到佳能80D则走自动触发路线
```

走手动路线则约定：拍完照立即用读卡器/Wi-Fi 传输把新文件放进 `data/captures/_incoming/`，`capture.py` 从该目录读取未处理的最新文件来模拟「采集」动作。

### Step 2 · capture.py

`src/visionlab/capture.py`：

```python
import argparse
import csv
import logging
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

import cv2

from .imaging.template_match import match_template
from .logging_setup import setup_logging

log = logging.getLogger(__name__)

CAPTURE_DIR = Path("data/captures")
META_CSV = CAPTURE_DIR / "metadata.csv"


def next_filename(seq: int) -> str:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"part_{ts}_{seq:03d}.jpg"


def capture_via_gphoto2(dst_path: Path) -> None:
    subprocess.run(
        ["gphoto2", "--capture-image-and-download", f"--filename={dst_path}"],
        check=True,
    )


def import_manual(src_path: Path, dst_path: Path) -> None:
    shutil.copy(src_path, dst_path)


def record_metadata(filename: str, score: float, found: bool, note: str) -> None:
    META_CSV.parent.mkdir(parents=True, exist_ok=True)
    is_new = not META_CSV.exists()
    with META_CSV.open("a", newline="") as f:
        writer = csv.writer(f)
        if is_new:
            writer.writerow(["filename", "timestamp", "match_score", "found", "note"])
        writer.writerow([filename, datetime.now().isoformat(), f"{score:.3f}", found, note])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["gphoto2", "manual"], required=True)
    parser.add_argument("--manual-src", help="手动模式下待导入的源文件路径")
    parser.add_argument("--seq", type=int, required=True)
    parser.add_argument("--template", default="data/templates/part_template.jpg")
    parser.add_argument("--threshold", type=float, default=0.6)
    parser.add_argument("--note", default="")
    args = parser.parse_args()
    setup_logging()

    CAPTURE_DIR.mkdir(parents=True, exist_ok=True)
    filename = next_filename(args.seq)
    dst_path = CAPTURE_DIR / filename

    if args.mode == "gphoto2":
        capture_via_gphoto2(dst_path)
    else:
        import_manual(Path(args.manual_src), dst_path)

    scene = cv2.imread(str(dst_path))
    template = cv2.imread(args.template)
    scene_gray = cv2.cvtColor(scene, cv2.COLOR_BGR2GRAY)
    template_gray = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
    _loc, score = match_template(scene_gray, template_gray)
    found = score >= args.threshold

    log.info("采集完成 %s，定位分数=%.3f 判定=%s", filename, score, "找到" if found else "未找到")
    record_metadata(filename, score, found, args.note)


if __name__ == "__main__":
    main()
```

### Step 3 · 光源/支架调试 + 连续采集验证

```bash
# 固定工位后连续拍 10 张（手动模式示例，循环改 --seq 和 --manual-src）
for i in $(seq 1 10); do
  poetry run python -m visionlab.capture --mode manual --manual-src /tmp/shot.jpg --seq $i --note "fixed_light_v1"
done
```

读 `data/captures/metadata.csv` 统计 `match_score` 均值/标准差（可用一个简短的 pandas 片段或 `csv` 模块自己算），和「光源随意摆放」时的早期测试对比，确认调试后标准差变小、成功率提升。

### Step 4 · 单测 + 提交

`tests/test_capture.py`：

```python
import re

from visionlab.capture import next_filename


def test_filename_format_and_uniqueness():
    name1 = next_filename(1)
    name2 = next_filename(2)
    assert re.match(r"part_\d{8}_\d{6}_\d{3}\.jpg", name1)
    assert name1 != name2
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week11): standardized capture script with naming + localization + metadata"
git push
```
