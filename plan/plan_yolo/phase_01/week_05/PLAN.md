# Week 05 PLAN · 滤波 + 阈值（Phase01 · 第2月 · 第1周）

## 0. 本周只做一件事

拍 3 种不同光照条件下的样品照片，写滤波去噪（高斯/中值）+ 自适应阈值分割脚本，验证不同光照下分割都稳定。

不碰：形态学（Week06）、轮廓提取（Week07）。本周输出到「干净的二值图」为止，不做后续轮廓分析。

## 1. 资产锚点

- 项目1/项目2 的通用预处理基础（phase_01 week_05 README）。
- 本周之后多出来的东西：`src/visionlab/imaging/filter_threshold.py` + `data/samples/lighting_{normal,bright,dim}/` 三组照片 + 对应二值化结果对比图。

## 2. 起点（前置确认）

```bash
cd ~/lab/vision-lab
poetry run pytest -q
mkdir -p data/samples/lighting_normal data/samples/lighting_bright data/samples/lighting_dim
ls docs/biz/samples.md   # 确认 Week04 采购的样品已到货，没到货先用手头任意小零件代替
```

## 3. 验收清单

- [ ] 用同一个样品在 3 种光照条件下各拍 ≥2 张照片（正常室内光 / 加补光偏亮 / 遮挡偏暗），存入对应 `data/samples/lighting_*/` 目录
- [ ] `poetry run python -m visionlab.imaging.filter_threshold --src <path> --blur gaussian --dst ...` 和 `--blur median` 均可运行并输出去噪后的灰度图
- [ ] 自适应阈值分割（`cv2.adaptiveThreshold`）在 3 种光照下都跑通，输出二值图保存到 `data/sample_outputs/threshold/`
- [ ] 写一个简单稳定性判断：计算每张二值图中「前景像素占比」，3 种光照下占比波动 ≤ 预设阈值（如相对偏差 <30%），脚本打印 PASS/FAIL
- [ ] `tests/test_filter_threshold.py` 覆盖高斯/中值滤波输出 shape 不变、阈值图只含 0/255 两种值
- [ ] `docs/notes/week05.md` 记录：固定阈值 vs 自适应阈值在不同光照下的效果差异（至少 3 句话）
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 45min | P0 | 布置简易光源/支架，3 种光照各拍照片 |
| 工作日晚 ×1 | 75min | P0 | 高斯/中值滤波函数 + CLI |
| 工作日晚 ×1 | 90min | P0 | 自适应阈值分割函数 + CLI |
| 周末 ×1 | 90min | P0 | 稳定性判断逻辑（前景占比对比）+ 跑 3 组光照验证 |
| 周末 ×1 | 60min | P1 | 单测 + 笔记 + 推送 |

时间不足时最低保留：至少 2 种光照拍照 + 高斯滤波 + 自适应阈值跑通（中值滤波和稳定性判断可以延后）。

## 5. 本周学习要点

- 高斯滤波核越大，去噪越强但边缘越模糊；中值滤波对椒盐噪声（孤立亮/暗点）效果比高斯好，且更好地保留边缘，但计算量更大。
- 固定阈值 `cv2.threshold(img, T, 255, cv2.THRESH_BINARY)` 在光照不均匀时会失败（同一张图有的区域过曝有的欠曝）；自适应阈值 `cv2.adaptiveThreshold` 对每个局部窗口单独算阈值，能适应不均匀光照。
- `ADAPTIVE_THRESH_GAUSSIAN_C` 比 `ADAPTIVE_THRESH_MEAN_C` 对局部突变更平滑；`blockSize` 必须是奇数，太小会把噪声也当成前景，太大会退化成接近全局阈值。
- 评估「分割稳不稳定」最简单的量化指标：前景像素占比（`(img==255).sum() / img.size`），同一个样品在不同光照下这个值应该接近。
- 资料：https://docs.opencv.org/4.x/d4/d13/tutorial_py_filtering.html 、https://docs.opencv.org/4.x/d7/d4d/tutorial_py_thresholding.html

## 6. 执行步骤

### Step 1 · 拍摄 3 种光照样本

用富士 X100VI / 佳能 80D（或手机临时替代）对同一个样品分别拍摄：
- `lighting_normal/`：正常室内灯光
- `lighting_bright/`：加一盏台灯或手机手电筒补光
- `lighting_dim/`：拉窗帘/关主灯，仅环境光

每组 ≥2 张，命名 `part01_shot1.jpg` 风格，导入对应目录。

### Step 2 · 滤波 + 阈值模块

`src/visionlab/imaging/filter_threshold.py`：

```python
import argparse
import logging

import cv2
import numpy as np

from ..logging_setup import setup_logging
from .io_utils import read_image, save_image

log = logging.getLogger(__name__)


def denoise(gray: np.ndarray, method: str, ksize: int = 5) -> np.ndarray:
    if method == "gaussian":
        return cv2.GaussianBlur(gray, (ksize, ksize), 0)
    if method == "median":
        return cv2.medianBlur(gray, ksize)
    raise ValueError(f"不支持的滤波方式: {method}")


def adaptive_binarize(gray: np.ndarray, block_size: int = 31, c: int = 5) -> np.ndarray:
    return cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV,
        block_size, c,
    )


def foreground_ratio(binary: np.ndarray) -> float:
    return float((binary == 255).sum()) / binary.size


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", required=True)
    parser.add_argument("--blur", choices=["gaussian", "median"], default="gaussian")
    parser.add_argument("--dst", required=True)
    args = parser.parse_args()
    setup_logging()

    img = read_image(args.src)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    denoised = denoise(gray, args.blur)
    binary = adaptive_binarize(denoised)
    ratio = foreground_ratio(binary)
    log.info("前景占比=%.3f", ratio)
    save_image(binary, args.dst)


if __name__ == "__main__":
    main()
```

逐个光照目录跑一遍：

```bash
for d in normal bright dim; do
  for f in data/samples/lighting_$d/*; do
    name=$(basename "$f")
    poetry run python -m visionlab.imaging.filter_threshold \
      --src "$f" --blur gaussian \
      --dst "data/sample_outputs/threshold/${d}_${name}"
  done
done
```

### Step 3 · 稳定性判断脚本

在 `filter_threshold.py` 补一个批量比较函数（或新建 `stability_check.py`），读取 3 组光照处理结果的 `foreground_ratio`，计算相对标准差，打印 PASS/FAIL：

```python
def check_stability(ratios: list[float], tolerance: float = 0.3) -> bool:
    mean = sum(ratios) / len(ratios)
    max_dev = max(abs(r - mean) / mean for r in ratios)
    passed = max_dev <= tolerance
    print(f"ratios={ratios} max_dev={max_dev:.2f} tolerance={tolerance} -> {'PASS' if passed else 'FAIL'}")
    return passed
```

若 FAIL，调整 `block_size`/`c` 或优先改善光源布置，再重跑，不要死磕调参（TARGET.md 风险降级原则）。

### Step 4 · 单测 + 笔记 + 提交

`tests/test_filter_threshold.py`：

```python
import numpy as np

from visionlab.imaging.filter_threshold import adaptive_binarize, denoise, foreground_ratio


def _gray() -> np.ndarray:
    return np.random.randint(0, 255, (100, 100), dtype=np.uint8)


def test_denoise_preserves_shape():
    gray = _gray()
    assert denoise(gray, "gaussian").shape == gray.shape
    assert denoise(gray, "median").shape == gray.shape


def test_binarize_only_two_values():
    binary = adaptive_binarize(_gray())
    assert set(np.unique(binary)).issubset({0, 255})


def test_foreground_ratio_range():
    binary = adaptive_binarize(_gray())
    assert 0.0 <= foreground_ratio(binary) <= 1.0
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week05): gaussian/median filter + adaptive threshold + stability check"
git push
```
