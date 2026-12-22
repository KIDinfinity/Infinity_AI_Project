# Week 06 PLAN · 形态学（Phase01 · 第2月 · 第2周）

## 0. 本周只做一件事

对 Week05 产出的二值图做形态学处理（开运算去小噪点、闭运算补洞），用「处理前后对比图 + 噪声像素数统计」验证效果，且不破坏目标轮廓的大致形状。

不碰：轮廓查找/筛选（Week07）。本周止步于「干净的二值图」。

## 1. 资产锚点

- 承接 Week05，为 Week07 轮廓检测提供干净的二值图（phase_01 week_06 README）。
- 本周之后多出来的东西：`src/visionlab/imaging/morphology.py` + 噪声对比统计脚本 + `data/sample_outputs/morph/` 下的前后对比图。

## 2. 起点（前置确认）

```bash
cd ~/lab/vision-lab
poetry run pytest -q
ls data/sample_outputs/threshold/   # 确认 Week05 的二值图还在，没有就重跑一次 Week05 命令补上
```

## 3. 验收清单

- [ ] `src/visionlab/imaging/morphology.py` 实现开运算（`cv2.MORPH_OPEN`）、闭运算（`cv2.MORPH_CLOSE`）两个函数，CLI 可指定 `--op open|close` 和 `--ksize`
- [ ] 对 Week05 的 ≥3 张二值图分别跑开运算，统计「处理前后小连通域（噪点）数量」，开运算后数量明显下降（脚本打印具体数字对比，如 `noise_blobs: 42 -> 3`）
- [ ] 对至少 1 张「目标区域有小孔洞」的二值图跑闭运算，验证孔洞被填补（目视对比 + 打印前景像素数变化）
- [ ] 用 `cv2.connectedComponentsWithStats` 统计处理前后最大连通域面积，验证形态学处理没有把目标主体「腐蚀没了」（最大连通域面积变化 <15%）
- [ ] `tests/test_morphology.py` 覆盖开/闭运算输出仍是二值图（只含 0/255）
- [ ] `docs/notes/week06.md` 记录：开运算 vs 闭运算分别解决什么问题（各 1-2 句话）+ kernel 大小怎么选的
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 60min | P0 | 开/闭运算函数 + CLI |
| 工作日晚 ×1 | 75min | P0 | 噪点连通域统计脚本（`connectedComponentsWithStats`） |
| 工作日晚 ×1 | 60min | P0 | 对 Week05 全部光照组二值图批量跑开运算，对比效果 |
| 周末 ×1 | 60min | P0 | kernel 大小调参（找到「去噪 vs 不破坏目标」的平衡点） |
| 周末 ×1 | 45min | P1 | 单测 + 笔记 + 推送 |

时间不足时最低保留：开运算去噪 + 连通域统计对比（闭运算和参数调优可延后到有孔洞样本时再做）。

## 5. 本周学习要点

- 开运算 = 先腐蚀后膨胀，去掉比 kernel 小的噪点/毛刺，但会轻微收缩目标边缘；闭运算 = 先膨胀后腐蚀，填补目标内部的小孔洞/缺口，但会轻微膨胀目标边缘。
- kernel（结构元）形状通常用 `cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))` 比纯矩形更贴近真实轮廓；k 从小往大试（3→5→7），先用最小能去掉噪点的尺寸，避免过度腐蚀细节。
- `cv2.connectedComponentsWithStats` 返回每个连通域的面积（`stats[:, cv2.CC_STAT_AREA]`），用它既能统计噪点数量（面积小的连通域个数），也能验证目标主体面积是否被破坏。
- 形态学操作顺序有讲究：噪点多且分散先做开运算；目标内部有孔洞先做闭运算；两者都有可以先开后闭。
- 资料：https://docs.opencv.org/4.x/d9/d61/tutorial_py_morphological_ops.html 、https://docs.opencv.org/4.x/de/d01/group__imgproc__transform.html

## 6. 执行步骤

### Step 1 · 开/闭运算模块

`src/visionlab/imaging/morphology.py`：

```python
import argparse
import logging

import cv2
import numpy as np

from ..logging_setup import setup_logging
from .io_utils import read_image, save_image

log = logging.getLogger(__name__)


def _kernel(ksize: int) -> np.ndarray:
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (ksize, ksize))


def apply_open(binary: np.ndarray, ksize: int = 3) -> np.ndarray:
    return cv2.morphologyEx(binary, cv2.MORPH_OPEN, _kernel(ksize))


def apply_close(binary: np.ndarray, ksize: int = 3) -> np.ndarray:
    return cv2.morphologyEx(binary, cv2.MORPH_CLOSE, _kernel(ksize))


def count_blobs(binary: np.ndarray) -> tuple[int, int]:
    """返回 (连通域总数（不含背景）, 最大连通域面积)。"""
    n, _, stats, _ = cv2.connectedComponentsWithStats(binary, connectivity=8)
    areas = stats[1:, cv2.CC_STAT_AREA]  # 跳过背景(0号)
    return n - 1, int(areas.max()) if len(areas) else 0


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", required=True)
    parser.add_argument("--op", choices=["open", "close"], required=True)
    parser.add_argument("--ksize", type=int, default=3)
    parser.add_argument("--dst", required=True)
    args = parser.parse_args()
    setup_logging()

    binary = cv2.imread(args.src, cv2.IMREAD_GRAYSCALE)
    before_n, before_max = count_blobs(binary)
    fn = apply_open if args.op == "open" else apply_close
    out = fn(binary, args.ksize)
    after_n, after_max = count_blobs(out)

    log.info(
        "连通域数 %d -> %d；最大连通域面积 %d -> %d（面积变化 %.1f%%）",
        before_n, after_n, before_max, after_max,
        100 * (after_max - before_max) / max(before_max, 1),
    )
    save_image(out, args.dst)


if __name__ == "__main__":
    main()
```

### Step 2 · 批量跑 Week05 的二值图

```bash
for f in data/sample_outputs/threshold/*; do
  name=$(basename "$f")
  poetry run python -m visionlab.imaging.morphology \
    --src "$f" --op open --ksize 3 \
    --dst "data/sample_outputs/morph/open_${name}"
done
```

观察日志里「连通域数」下降幅度；如果下降不明显，把 `--ksize` 调到 5 再试一次，记录哪个尺寸效果最好。

### Step 3 · 闭运算验证孔洞填补

找一张目标内部有明显小孔（如密封圈/垫片的局部反光导致的误判黑点）二值图，跑：

```bash
poetry run python -m visionlab.imaging.morphology \
  --src data/sample_outputs/threshold/<带孔洞的文件> --op close --ksize 5 \
  --dst data/sample_outputs/morph/closed.jpg
```

对比前景像素数（`foreground_ratio`，复用 Week05 的函数）变化，确认孔洞被填上。

### Step 4 · 单测 + 笔记 + 提交

`tests/test_morphology.py`：

```python
import numpy as np

from visionlab.imaging.morphology import apply_close, apply_open, count_blobs


def _binary_with_noise() -> np.ndarray:
    img = np.zeros((100, 100), dtype=np.uint8)
    img[30:70, 30:70] = 255          # 主体
    img[5, 5] = 255                  # 孤立噪点
    return img


def test_open_reduces_blob_count():
    img = _binary_with_noise()
    before, _ = count_blobs(img)
    after, _ = count_blobs(apply_open(img, 3))
    assert after <= before


def test_output_is_binary():
    img = _binary_with_noise()
    out = apply_close(img, 3)
    assert set(np.unique(out)).issubset({0, 255})
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week06): morphology open/close + connected-component noise check"
git push
```
