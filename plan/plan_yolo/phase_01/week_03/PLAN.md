# Week 03 PLAN · 颜色空间 + 直方图 + 图像读写（Phase01 · 第1月 · 第3周）

## 0. 本周只做一件事

写 4 个带日志、可配置的小工具脚本：图像读取/保存、ROI 裁剪、直方图均衡、颜色空间转换（RGB/BGR ↔ Gray ↔ HSV），全部可通过命令行跑通，覆盖最小单测。

不碰：滤波/阈值（Week05）、形态学/轮廓（Week06-07）。本周所有脚本只做「变换 + 保存」，不做二值化判定。

## 1. 资产锚点

- 第1月核心交付——具备基础图像处理脚本能力（phase_01 README）。
- 本周之后多出来的东西：`src/visionlab/imaging/{io_utils,roi,histogram,color_space}.py` 四个模块 + 对应 CLI 入口 + `data/sample_outputs/` 下可对比的输出图。

## 2. 起点（前置确认）

```bash
cd ~/lab/vision-lab
poetry run pytest -q
ls data/sample.jpg || poetry run python -m visionlab.image_inspect --help  # 确认 Week02 产出还在
mkdir -p src/visionlab/imaging data/sample_outputs
touch src/visionlab/imaging/__init__.py
```

## 3. 验收清单

- [ ] `poetry run python -m visionlab.imaging.io_utils --src data/sample.jpg --dst data/sample_outputs/copy.jpg` 读写成功并打日志（文件大小、shape）
- [ ] `poetry run python -m visionlab.imaging.roi --src data/sample.jpg --box 50,50,200,200 --dst data/sample_outputs/roi.jpg` 裁出指定区域，shape 与 box 一致
- [ ] `poetry run python -m visionlab.imaging.histogram --src data/sample.jpg --dst data/sample_outputs/eq.jpg` 输出均衡化后的图，且能打印均衡前后直方图的标准差对比（体现对比度变化）
- [ ] `poetry run python -m visionlab.imaging.color_space --src data/sample.jpg --mode hsv --dst data/sample_outputs/hsv.jpg` 支持至少 `gray`/`hsv` 两种模式且输出正确 shape（gray 为 2 维，hsv 为 3 维）
- [ ] 四个模块均读取 `configs/default.yaml` 里新增的 `output_dir` 配置项，而不是硬编码路径
- [ ] `poetry run pytest -q` 新增单测（每个模块至少 1 个）全部通过
- [ ] 用真实相机拍 1 张样品照片替换占位图，重跑以上命令确认不报错
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 60min | P0 | io_utils（读/写 + 日志 + 配置） |
| 工作日晚 ×1 | 60min | P0 | roi 裁剪模块 |
| 工作日晚 ×1 | 90min | P0 | histogram 均衡模块 + 直方图统计打印 |
| 周末 ×1 | 90min | P0 | color_space 转换模块（gray/hsv） |
| 周末 ×1 | 60min | P1 | 真实相机拍照替换占位图 + 单测 + 推送 |

时间不足时最低保留：io_utils + roi + color_space（histogram 可压缩为一个最简函数，不做统计打印）。

## 5. 本周学习要点

- `cv2.imread`/`cv2.imwrite` 根据扩展名自动编解码；写文件前要 `Path(dst).parent.mkdir(parents=True, exist_ok=True)`，否则路径不存在会静默失败返回 `False`。
- ROI 裁剪本质是 numpy 切片 `img[y:y+h, x:x+w]`，没有专门的 OpenCV API；越界需要提前 clip 到图像边界，否则切片结果会变小而不是报错。
- 直方图均衡 `cv2.equalizeHist` 只接受单通道灰度图；彩色图想均衡通常转 `YCrCb`/`HSV`，只对亮度通道（Y 或 V）均衡再转回去，避免颜色失真。
- `cv2.cvtColor(img, cv2.COLOR_BGR2HSV)`：H 范围是 0–179（不是 0–360，8-bit 存不下 360，OpenCV 砍半），S/V 是 0–255。
- 资料：https://docs.opencv.org/4.x/d2/de8/group__core__array.html （equalizeHist）、https://docs.opencv.org/4.x/de/d25/imgproc_color_conversions.html 、https://docs.opencv.org/4.x/d4/d1b/tutorial_histogram_equalization.html

## 6. 执行步骤

### Step 1 · io_utils

`src/visionlab/imaging/io_utils.py`：

```python
import argparse
import logging
from pathlib import Path

import cv2
import numpy as np

from ..logging_setup import setup_logging

log = logging.getLogger(__name__)


def read_image(path: str) -> np.ndarray:
    img = cv2.imread(path)
    if img is None:
        raise FileNotFoundError(f"无法读取: {path}")
    return img


def save_image(img: np.ndarray, path: str) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    ok = cv2.imwrite(path, img)
    if not ok:
        raise IOError(f"写入失败: {path}")
    log.info("已保存 %s shape=%s size=%d bytes", path, img.shape, Path(path).stat().st_size)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", required=True)
    parser.add_argument("--dst", required=True)
    args = parser.parse_args()
    setup_logging()
    img = read_image(args.src)
    save_image(img, args.dst)


if __name__ == "__main__":
    main()
```

### Step 2 · ROI 裁剪

`src/visionlab/imaging/roi.py`：

```python
import argparse
import logging

import numpy as np

from ..logging_setup import setup_logging
from .io_utils import read_image, save_image

log = logging.getLogger(__name__)


def crop(img: np.ndarray, box: tuple[int, int, int, int]) -> np.ndarray:
    x, y, w, h = box
    H, W = img.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        raise ValueError(f"无效 ROI: {box}, 图像尺寸 {img.shape[:2]}")
    return img[y0:y1, x0:x1]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", required=True)
    parser.add_argument("--dst", required=True)
    parser.add_argument("--box", required=True, help="x,y,w,h")
    args = parser.parse_args()
    setup_logging()
    box = tuple(int(v) for v in args.box.split(","))
    img = read_image(args.src)
    roi = crop(img, box)  # type: ignore[arg-type]
    log.info("ROI shape=%s", roi.shape)
    save_image(roi, args.dst)


if __name__ == "__main__":
    main()
```

### Step 3 · 直方图均衡

`src/visionlab/imaging/histogram.py`：

```python
import argparse
import logging

import cv2
import numpy as np

from ..logging_setup import setup_logging
from .io_utils import read_image, save_image

log = logging.getLogger(__name__)


def equalize(img: np.ndarray) -> np.ndarray:
    if img.ndim == 2:
        return cv2.equalizeHist(img)
    ycrcb = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)
    ycrcb[:, :, 0] = cv2.equalizeHist(ycrcb[:, :, 0])
    return cv2.cvtColor(ycrcb, cv2.COLOR_YCrCb2BGR)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", required=True)
    parser.add_argument("--dst", required=True)
    args = parser.parse_args()
    setup_logging()
    img = read_image(args.src)
    gray_before = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if img.ndim == 3 else img
    eq = equalize(img)
    gray_after = cv2.cvtColor(eq, cv2.COLOR_BGR2GRAY) if eq.ndim == 3 else eq
    log.info(
        "均衡前后灰度标准差: %.2f -> %.2f（越大对比度越强）",
        gray_before.std(), gray_after.std(),
    )
    save_image(eq, args.dst)


if __name__ == "__main__":
    main()
```

### Step 4 · 颜色空间转换

`src/visionlab/imaging/color_space.py`：

```python
import argparse
import logging

import cv2
import numpy as np

from ..logging_setup import setup_logging
from .io_utils import read_image, save_image

log = logging.getLogger(__name__)

MODES = {
    "gray": cv2.COLOR_BGR2GRAY,
    "hsv": cv2.COLOR_BGR2HSV,
}


def convert(img: np.ndarray, mode: str) -> np.ndarray:
    if mode not in MODES:
        raise ValueError(f"不支持的 mode: {mode}, 可选 {list(MODES)}")
    return cv2.cvtColor(img, MODES[mode])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", required=True)
    parser.add_argument("--dst", required=True)
    parser.add_argument("--mode", choices=list(MODES), required=True)
    args = parser.parse_args()
    setup_logging()
    img = read_image(args.src)
    out = convert(img, args.mode)
    log.info("转换后 shape=%s (gray 应为2维, hsv 应为3维)", out.shape)
    save_image(out, args.dst)


if __name__ == "__main__":
    main()
```

### Step 5 · 配置项 + 单测 + 真实拍摄

在 `configs/default.yaml` 增加 `output_dir: data/sample_outputs`，四个模块的 `--dst` 默认值改为从 `Settings.load().output_dir` 拼接（可选 P1，先保证 CLI 可手动传 `--dst` 跑通）。

`tests/test_imaging.py`：

```python
import numpy as np

from visionlab.imaging.color_space import convert
from visionlab.imaging.histogram import equalize
from visionlab.imaging.roi import crop


def _sample() -> np.ndarray:
    return np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)


def test_crop_within_bounds():
    img = _sample()
    out = crop(img, (10, 10, 30, 30))
    assert out.shape == (30, 30, 3)


def test_convert_gray_is_2d():
    assert convert(_sample(), "gray").ndim == 2


def test_equalize_preserves_shape():
    img = _sample()
    assert equalize(img).shape == img.shape
```

用手机或佳能80D/富士X100VI 拍 1 张待测样品，导入 `data/sample.jpg` 替换占位图，重跑全部四条命令确认无报错。

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week03): io/roi/histogram/color-space scripts"
git push
```
