# Week 09 PLAN · Canny 边缘检测（Phase01 · 第3月 · 第1周）

## 0. 本周只做一件事

实现可交互调参的 Canny 边缘检测脚本（trackbar 拖动阈值），对比它和 Week07 轮廓法在同一批样品上的效果差异，写清楚各自适用场景。

不碰：模板匹配（Week10）。Harris 角点本周只需要知道概念，不写代码。

## 1. 资产锚点

- 为 Week10 模板匹配提供边缘特征基础（phase_01 week_09 README）。
- 本周之后多出来的东西：`src/visionlab/imaging/edge.py`（含交互调参工具）+ `docs/notes/week09.md` 的方法对比笔记。

## 2. 起点（前置确认）

```bash
cd ~/lab/vision-lab
poetry run pytest -q
ls data/sample_outputs/pipeline/   # 确认 Week08 的 OK/NG 输出还在，作为对比基准
```

## 3. 验收清单

- [ ] `src/visionlab/imaging/edge.py` 提供 `canny(gray, low, high) -> np.ndarray` 函数并有 CLI（`--low --high` 可传固定值运行）
- [ ] 提供一个交互式调参入口（`--interactive` 参数触发 `cv2.createTrackbar` 窗口），拖动滑条实时看边缘图变化，手动记录「对当前样品效果最好」的 low/high 组合
- [ ] 对同一张样品图分别跑 Canny 边缘检测和 Week07 轮廓法，两张输出图并排保存到 `data/sample_outputs/compare_week09/`
- [ ] `docs/notes/week09.md` 写清楚：Canny 得到的是「边缘线」不是「闭合区域」，轮廓法得到的是「可直接算面积/周长的闭合轮廓」；什么场景下边缘检测更合适（如需要知道精确边界位置、后续做角点/直线检测），什么场景轮廓法更合适（如需要整体形状做 OK/NG 判定，本项目第2月场景）
- [ ] `tests/test_edge.py` 覆盖 Canny 输出是二值图（只含 0/255）且 shape 不变
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 60min | P0 | Canny 基础函数 + 固定参数 CLI |
| 工作日晚 ×1 | 90min | P0 | trackbar 交互调参窗口 |
| 工作日晚 ×1 | 60min | P0 | 对样品图找到效果较好的 low/high 组合并记录 |
| 周末 ×1 | 60min | P0 | Canny vs 轮廓法对比图 + 笔记 |
| 周末 ×1 | 45min | P1 | 单测 + 推送 |

时间不足时最低保留：Canny 固定参数版本能跑通 + 对比笔记（交互调参窗口可延后，手动试几组 low/high 代替）。

## 5. 本周学习要点

- Canny 是多步算法：高斯模糊降噪 → Sobel 算子求梯度幅值和方向 → 非极大值抑制细化边缘 → 双阈值（high/low）+ 边缘连接判定最终边缘。
- `high` 阈值决定「确定是边缘」的起点，`low` 阈值决定「若与确定边缘相连也算边缘」的延伸范围；经验比例 `high:low ≈ 2:1` 或 `3:1` 是常见起点，但实际要根据图片对比度试。
- `cv2.createTrackbar` 配合 `cv2.imshow` 可以做到拖滑条实时看效果，是手动调参效率最高的方式，比反复改代码里的数字重跑快得多。
- Canny 输出的是边缘线（可能不闭合），不能直接 `cv2.contourArea`；如果需要闭合区域统计面积，得先用轮廓法或对边缘图做形态学闭运算再找轮廓。
- Harris 角点检测（仅了解）：用于找图像中「两个方向梯度都大」的点（角点），常用于特征匹配/拼接，本阶段不需要深入，知道这个名词和大致用途即可。
- 资料：https://docs.opencv.org/4.x/da/d22/tutorial_py_canny.html 、https://docs.opencv.org/4.x/d9/dc5/tutorial_py_trackbar.html

## 6. 执行步骤

### Step 1 · Canny 基础函数

`src/visionlab/imaging/edge.py`：

```python
import argparse
import logging

import cv2
import numpy as np

from ..logging_setup import setup_logging
from .io_utils import read_image, save_image

log = logging.getLogger(__name__)


def canny(gray: np.ndarray, low: int, high: int) -> np.ndarray:
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    return cv2.Canny(blurred, low, high)


def interactive_tune(gray: np.ndarray) -> tuple[int, int]:
    window = "canny-tune"
    cv2.namedWindow(window)
    cv2.createTrackbar("low", window, 50, 255, lambda _v: None)
    cv2.createTrackbar("high", window, 150, 255, lambda _v: None)
    while True:
        low = cv2.getTrackbarPos("low", window)
        high = cv2.getTrackbarPos("high", window)
        edges = canny(gray, low, high)
        cv2.imshow(window, edges)
        key = cv2.waitKey(50) & 0xFF
        if key == 27:  # ESC 退出并记录当前参数
            break
    cv2.destroyWindow(window)
    log.info("最终选择 low=%d high=%d", low, high)
    return low, high


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", required=True)
    parser.add_argument("--dst", required=True)
    parser.add_argument("--low", type=int, default=50)
    parser.add_argument("--high", type=int, default=150)
    parser.add_argument("--interactive", action="store_true")
    args = parser.parse_args()
    setup_logging()

    img = read_image(args.src)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    if args.interactive:
        low, high = interactive_tune(gray)
    else:
        low, high = args.low, args.high
    edges = canny(gray, low, high)
    save_image(edges, args.dst)


if __name__ == "__main__":
    main()
```

### Step 2 · 交互调参 + 记录最佳参数

```bash
poetry run python -m visionlab.imaging.edge --src data/sample.jpg --dst /tmp/edge.jpg --interactive
```

拖滑条找到边缘清晰且噪声少的组合，记到 `docs/notes/week09.md`：「样品 X 下 low=.. high=.. 效果最好」。之后用这组固定参数跑批量对比。

### Step 3 · Canny vs 轮廓法对比

```bash
mkdir -p data/sample_outputs/compare_week09
poetry run python -m visionlab.imaging.edge --src data/sample.jpg --dst data/sample_outputs/compare_week09/canny.jpg --low <记录值> --high <记录值>
poetry run python -m visionlab.imaging.contours --binary data/sample_outputs/morph/<对应文件> --original data/sample.jpg --dst data/sample_outputs/compare_week09/contour.jpg
```

把两张图放一起写进笔记，说明差异（边缘线 vs 闭合区域）。

### Step 4 · 单测 + 提交

`tests/test_edge.py`：

```python
import numpy as np

from visionlab.imaging.edge import canny


def test_canny_output_shape_and_binary():
    gray = np.random.randint(0, 255, (100, 100), dtype=np.uint8)
    edges = canny(gray, 50, 150)
    assert edges.shape == gray.shape
    assert set(np.unique(edges)).issubset({0, 255})
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week09): canny edge detection with interactive tuning + comparison notes"
git push
```
