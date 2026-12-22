# Week 18 PLAN · 像素当量（Phase02 · 第5月 · 第2周）

## 0. 本周只做一件事

用已知尺寸的标尺/参照物建立「像素-物理尺寸（mm）」换算关系（像素当量），验证对一个已知尺寸的样品测出的物理长度误差可控（目标 <3%）。

不碰：实际垫片/密封圈外径内径测量逻辑和公差判定（Week19）。本周只验证「换算关系本身准不准」。

## 1. 资产锚点

- 测量逻辑的核心前提，没有它无法输出真实尺寸（phase_02 week_18 README）。
- 本周之后多出来的东西：`src/dimmeasure/pixel_scale.py` + 标尺标定记录 + 换算误差验证报告。

## 2. 起点（前置确认）

```bash
cd ~/lab/dim-measure
poetry run pytest -q
ls data/sample_outputs/perspective_card.jpg   # 确认 Week17 透视变换还能用
```

## 3. 验收清单

- [ ] 拍 1 张包含精密钢直尺（或其他已知精确刻度的标尺）平放在工件同一平面的照片，走完整链路（畸变校正 → 透视变换，俯视角度）
- [ ] `src/dimmeasure/pixel_scale.py` 实现：给定图中两个已知物理距离的点（如尺子上 0mm 和 50mm 刻度的像素坐标），计算 `mm_per_pixel`
- [ ] 用算出的 `mm_per_pixel` 反推尺子上另一段已知距离（如 0mm 到 100mm），验证换算误差 <3%
- [ ] 再用同一个换算关系测量 1 个「已知真实尺寸」的标准件（如用卡尺量过的垫片外径），对比测量值与卡尺实测值的误差，同样要求 <3%（若超差需要排查：标定误差、透视变换角点选取误差、相机距离变化等）
- [ ] `mm_per_pixel` 结果和标定参数一起持久化到配置文件，供 Week19 测量逻辑直接复用
- [ ] `tests/test_pixel_scale.py` 覆盖基础换算计算正确性（已知像素距离和物理距离，反推 mm_per_pixel 数值正确）
- [ ] `docs/notes/week18.md` 记录误差来源分析（如果超差，分析是标定/透视/对焦哪个环节引入的误差）
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 60min | P0 | pixel_scale 计算函数 |
| 工作日晚 ×1 | 60min | P0 | 拍摄标尺照片 + 走完整畸变校正+透视变换链路 |
| 工作日晚 ×1 | 75min | P0 | 换算误差自验证（尺子内部交叉验证） |
| 周末 ×1 | 60min | P0 | 用已知尺寸标准件做真实测量误差验证 |
| 周末 ×1 | 45min | P1 | 单测 + 笔记 + 推送 |

时间不足时最低保留：换算函数 + 尺子交叉验证（标准件验证可以放到 Week19 一起做，但至少要有一次数字证明误差量级）。

## 5. 本周学习要点

- 像素当量（mm/pixel）的计算最简单形式：`mm_per_pixel = 已知物理距离 / 对应像素距离`；精度取决于「已知物理距离」量得多准、「对应像素距离」取点多精确。
- 最佳实践是在同一张图里选取两段不同长度的已知距离分别计算 mm_per_pixel，互相验证一致性，而不是只算一次就当作最终结果。
- 像素当量只在「标定距离」这个拍摄条件下成立：如果相机离工件的距离变化了（比如下次拍摄支架高度没固定好），像素当量会跟着变化，所以固定拍摄支架高度/角度是测量系统稳定性的前提（为 Week19-20 的重复性测量打基础）。
- 误差来源排查顺序：先看标定本身（Week14 重投影误差是否达标）、再看透视变换取点是否精确（手动点选误差可能有 1-2 像素）、最后看对焦/景深是否导致边缘模糊影响取点精度。
- 资料：复用 Week14、Week17 已学内容，无新增外部资料。

## 6. 执行步骤

### Step 1 · pixel_scale 模块

`src/dimmeasure/pixel_scale.py`：

```python
import argparse
import json
import logging
import math

from .logging_setup import setup_logging

log = logging.getLogger(__name__)


def compute_mm_per_pixel(pt1_px: tuple[float, float], pt2_px: tuple[float, float],
                          physical_distance_mm: float) -> float:
    pixel_distance = math.dist(pt1_px, pt2_px)
    return physical_distance_mm / pixel_distance


def pixels_to_mm(pixel_distance: float, mm_per_pixel: float) -> float:
    return pixel_distance * mm_per_pixel


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pt1", required=True, help="x,y")
    parser.add_argument("--pt2", required=True, help="x,y")
    parser.add_argument("--physical-mm", type=float, required=True)
    parser.add_argument("--out", default="configs/pixel_scale.json")
    args = parser.parse_args()
    setup_logging()

    pt1 = tuple(map(float, args.pt1.split(",")))
    pt2 = tuple(map(float, args.pt2.split(",")))
    scale = compute_mm_per_pixel(pt1, pt2, args.physical_mm)
    log.info("mm_per_pixel=%.5f", scale)

    with open(args.out, "w") as f:
        json.dump({"mm_per_pixel": scale, "reference_physical_mm": args.physical_mm}, f, indent=2)


if __name__ == "__main__":
    main()
```

### Step 2 · 拍摄 + 交叉验证

拍 1 张钢直尺平放（和工件同一拍摄平面）的照片，走畸变校正+透视变换，然后用 Week17 的鼠标点选工具或手动量取：
- 刻度 0mm 和 50mm 对应的像素坐标，算出 `mm_per_pixel_a`
- 刻度 0mm 和 100mm 对应的像素坐标，算出 `mm_per_pixel_b`

```bash
poetry run python -m dimmeasure.pixel_scale --pt1 "80,200" --pt2 "580,200" --physical-mm 50 --out /tmp/scale_a.json
poetry run python -m dimmeasure.pixel_scale --pt1 "80,200" --pt2 "1080,200" --physical-mm 100 --out /tmp/scale_b.json
```

对比两次算出的 `mm_per_pixel` 是否接近（误差 <3%），不一致则检查取点坐标是否精确。

### Step 3 · 标准件验证

用卡尺量 1 个垫片外径（真实值），在同一拍摄条件下拍照，量出外径对应的像素距离，乘以 `mm_per_pixel` 得到测量值，和卡尺真实值对比：

```python
measured_mm = pixels_to_mm(pixel_distance=320, mm_per_pixel=0.0875)
print(f"测量值={measured_mm:.2f}mm")
```

把真实值/测量值/误差百分比记录到 `docs/notes/week18.md`。

### Step 4 · 单测 + 提交

`tests/test_pixel_scale.py`：

```python
from dimmeasure.pixel_scale import compute_mm_per_pixel, pixels_to_mm


def test_compute_mm_per_pixel():
    scale = compute_mm_per_pixel((0, 0), (100, 0), physical_distance_mm=50)
    assert abs(scale - 0.5) < 1e-6


def test_pixels_to_mm_roundtrip():
    scale = compute_mm_per_pixel((0, 0), (200, 0), physical_distance_mm=100)
    mm = pixels_to_mm(200, scale)
    assert abs(mm - 100) < 1e-6
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week18): pixel-to-physical scale calibration + cross validation"
git push
```
