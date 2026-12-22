# Week 19 PLAN · 测量逻辑（Phase02 · 第5月 · 第3周）

## 0. 本周只做一件事

实现垫片/密封圈的外径内径测量逻辑（结合 Week07 轮廓检测 + Week18 像素当量）+ 公差判定，输出「测量值 + 是否超差」结果。

不碰：重复性误差分析和客户测试报告（Week20）。本周先把单次测量的核心算法跑通。

## 1. 资产锚点

- 项目1 的核心算法模块（phase_02 week_19 README）。
- 本周之后多出来的东西：`src/dimmeasure/measure.py` + 对若干垫片/密封圈样品的测量结果。

## 2. 起点（前置确认）

```bash
cd ~/lab/dim-measure
poetry run pytest -q
cat configs/pixel_scale.json   # Week18 的换算关系
ls ../vision-lab/src/visionlab/imaging/contours.py   # phase_01 的轮廓检测，本周会复用其思路
```

## 3. 验收清单

- [ ] `src/dimmeasure/measure.py` 实现：读图 → 畸变校正 → 透视变换（俯视，工件平面）→ 阈值分割+轮廓提取 → 对圆形/环形零件提取外径（最小外接圆）和内径（内部孔洞轮廓，若为环形零件如密封圈）→ 像素转物理尺寸
- [ ] 公差判定函数 `judge_tolerance(measured_mm, nominal_mm, tolerance_mm) -> (bool, detail)`，输出是否超差及偏差量
- [ ] 对 ≥3 个不同规格的垫片/密封圈样品分别测量外径（环形零件额外测内径），每个样品测量值和卡尺实测的标称值误差 <5%
- [ ] 至少构造 1 个「故意超差」的场景（如混入一个尺寸明显不同的零件，或设置一个很紧的公差范围）验证 NG 判定能正确触发
- [ ] CLI `poetry run python -m dimmeasure.measure --src <图> --calib configs/calib_params.json --scale configs/pixel_scale.json --nominal-od 20.0 --tolerance 0.5` 跑通并输出清晰结果
- [ ] `tests/test_measure.py` 覆盖公差判定逻辑（给定测量值/标称值/公差，正确输出 OK/NG）
- [ ] `docs/notes/week19.md` 记录内径提取的处理思路（环形零件轮廓层级问题：`RETR_CCOMP`/`RETR_TREE` 用法）
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 90min | P0 | 外径测量：阈值+轮廓+最小外接圆+换算 |
| 工作日晚 ×1 | 90min | P0 | 内径测量：环形零件内部孔洞轮廓提取（层级处理） |
| 工作日晚 ×1 | 60min | P0 | 公差判定函数 + CLI |
| 周末 ×1 | 75min | P0 | 多样品测量验证 + 超差场景验证 |
| 周末 ×1 | 45min | P1 | 单测 + 笔记 + 推送 |

时间不足时最低保留：外径测量 + 公差判定跑通（内径测量如果样品都是实心垫片可以先跳过，密封圈类再补）。

## 5. 本周学习要点

- 测量环形零件（密封圈）内径需要同时拿到外轮廓和内部孔洞轮廓：`cv2.findContours(binary, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)` 返回的 `hierarchy` 里，孔洞轮廓的 parent 指向外轮廓，用这个层级关系区分「外边界」和「内孔」。
- 外径测量优先用 `cv2.minEnclosingCircle` 取半径再乘 2；如果零件本身不是严格圆形（如略有磨损变形），也可以用 `cv2.boundingRect` 的对角线长度或轮廓的等效直径（`sqrt(4*面积/π)`）作为备选方案，记录在笔记里说明选型理由。
- 公差判定的核心不是「等不等于标称值」，而是「落不落在 [标称值-公差, 标称值+公差] 区间内」；超差时输出具体偏差量（而不仅是 OK/NG），方便后续报表和客户沟通「超差多少」。
- 真实测量系统的稳定性依赖拍摄条件固定（Week11 的支架标准化思路在这里延续）：每次测量前确认相机位置、光源没有变化，否则像素当量（Week18）会失真。
- 资料：https://docs.opencv.org/4.x/d9/d8b/tutorial_py_contours_hierarchy.html 、复用 Week07/Week18 已学内容。

## 6. 执行步骤

### Step 1 · 测量模块

`src/dimmeasure/measure.py`：

```python
import argparse
import json
import logging
import math

import cv2
import numpy as np

from .calib_store import load_calib
from .logging_setup import setup_logging
from .undistort import undistort

log = logging.getLogger(__name__)


def binarize(gray: np.ndarray) -> np.ndarray:
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    return cv2.adaptiveThreshold(
        blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 31, 5
    )


def measure_od_id(binary: np.ndarray, mm_per_pixel: float) -> dict:
    contours, hierarchy = cv2.findContours(binary, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        raise ValueError("未检测到轮廓")

    areas = [cv2.contourArea(c) for c in contours]
    outer_idx = int(np.argmax(areas))
    _center, outer_radius = cv2.minEnclosingCircle(contours[outer_idx])
    outer_diameter_mm = 2 * outer_radius * mm_per_pixel

    inner_diameter_mm = None
    for i, h in enumerate(hierarchy[0]):
        if h[3] == outer_idx:  # parent 是外轮廓 -> 内孔
            _c, inner_radius = cv2.minEnclosingCircle(contours[i])
            inner_diameter_mm = 2 * inner_radius * mm_per_pixel
            break

    return {"outer_diameter_mm": outer_diameter_mm, "inner_diameter_mm": inner_diameter_mm}


def judge_tolerance(measured_mm: float, nominal_mm: float, tolerance_mm: float) -> tuple[bool, str]:
    deviation = measured_mm - nominal_mm
    ok = abs(deviation) <= tolerance_mm
    detail = f"measured={measured_mm:.3f} nominal={nominal_mm:.3f} deviation={deviation:+.3f} tol=±{tolerance_mm}"
    return ok, detail


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", required=True)
    parser.add_argument("--calib", required=True)
    parser.add_argument("--scale", required=True)
    parser.add_argument("--nominal-od", type=float, required=True)
    parser.add_argument("--tolerance", type=float, required=True)
    args = parser.parse_args()
    setup_logging()

    calib = load_calib(args.calib)
    scale = json.loads(open(args.scale).read())["mm_per_pixel"]

    img = cv2.imread(args.src)
    img = undistort(img, calib.K_array(), calib.dist_array())
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    binary = binarize(gray)
    result = measure_od_id(binary, scale)

    ok, detail = judge_tolerance(result["outer_diameter_mm"], args.nominal_od, args.tolerance)
    log.info("外径判定 %s: %s", "OK" if ok else "NG", detail)
    if result["inner_diameter_mm"]:
        log.info("内径测量值=%.3fmm", result["inner_diameter_mm"])


if __name__ == "__main__":
    main()
```

### Step 2 · 多样品验证 + 超差场景

```bash
for f in data/samples/gaskets/*.jpg; do
  poetry run python -m dimmeasure.measure --src "$f" --calib configs/calib_params.json \
    --scale configs/pixel_scale.json --nominal-od 20.0 --tolerance 0.5
done

# 混入一个尺寸明显不同的零件，验证 NG 能被正确触发
poetry run python -m dimmeasure.measure --src data/samples/gaskets/wrong_size.jpg --calib configs/calib_params.json \
  --scale configs/pixel_scale.json --nominal-od 20.0 --tolerance 0.5
```

和卡尺实测值逐一对比，记录误差百分比。

### Step 3 · 单测 + 提交

`tests/test_measure.py`：

```python
from dimmeasure.measure import judge_tolerance


def test_judge_within_tolerance():
    ok, _ = judge_tolerance(measured_mm=20.2, nominal_mm=20.0, tolerance_mm=0.5)
    assert ok is True


def test_judge_out_of_tolerance():
    ok, _ = judge_tolerance(measured_mm=21.0, nominal_mm=20.0, tolerance_mm=0.5)
    assert ok is False
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week19): OD/ID measurement + tolerance judgement"
git push
```
