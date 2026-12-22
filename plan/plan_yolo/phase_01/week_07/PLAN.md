# Week 07 PLAN · 轮廓检测（Phase01 · 第2月 · 第3周）

## 0. 本周只做一件事

在 Week06 的干净二值图上做轮廓查找 + 面积/周长筛选，画出外接矩形和最小外接圆标注，验证能稳定提取零件轮廓。

不碰：Canny 边缘检测（Week09）、模板匹配（Week10）。本周只用轮廓法。

## 1. 资产锚点

- 第2月核心技能，直接支撑本月末的 OK/NG 判定 Demo（phase_01 week_07 README）。
- 本周之后多出来的东西：`src/visionlab/imaging/contours.py` + `data/sample_outputs/contours/` 下带标注框的输出图。

## 2. 起点（前置确认）

```bash
cd ~/lab/vision-lab
poetry run pytest -q
ls data/sample_outputs/morph/   # 确认 Week06 的形态学输出还在
```

## 3. 验收清单

- [ ] `src/visionlab/imaging/contours.py` 能对 Week06 的二值图调用 `cv2.findContours` 并返回轮廓列表
- [ ] 按面积（`cv2.contourArea`）和周长（`cv2.arcLength`）过滤掉明显是噪声的小轮廓，CLI 支持 `--min-area` 参数
- [ ] 对筛选后的轮廓画外接矩形（`cv2.boundingRect`）和最小外接圆（`cv2.minEnclosingCircle`），标注到原图并保存
- [ ] 对 ≥3 张不同样品/光照的图分别跑一遍，均能稳定提取出目标主体轮廓（数量在预期范围内，如每张图恰好 1-2 个主体轮廓，而不是几十个噪声轮廓）
- [ ] CLI 输出一行摘要日志：检测到的轮廓数、过滤后保留数、每个保留轮廓的面积/外接矩形尺寸
- [ ] `tests/test_contours.py` 覆盖面积过滤逻辑（构造一张有大小两个色块的二值图，验证只保留大的）
- [ ] `docs/notes/week07.md` 记录：`cv2.RETR_EXTERNAL` vs `RETR_TREE` 的区别、本周用了哪种及原因
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 75min | P0 | 轮廓查找 + 面积/周长筛选函数 |
| 工作日晚 ×1 | 75min | P0 | 外接矩形/最小外接圆标注 + 保存标注图 |
| 工作日晚 ×1 | 60min | P0 | 对多张不同样品/光照图批量验证稳定性 |
| 周末 ×1 | 60min | P0 | 调 `--min-area` 阈值，确认噪声被过滤、目标不丢失 |
| 周末 ×1 | 45min | P1 | 单测 + 笔记 + 推送 |

时间不足时最低保留：轮廓查找 + 面积过滤 + 外接矩形标注（最小外接圆和多样品验证可延后）。

## 5. 本周学习要点

- `cv2.findContours` 需要先转成二值图（Week05-06 的产出正好能直接用）；OpenCV 4.x 返回 `(contours, hierarchy)` 两个值（不是 3 个，和 3.x 教程不一致要注意）。
- `cv2.RETR_EXTERNAL` 只取最外层轮廓（适合「数一个零件轮廓」场景）；`cv2.RETR_TREE` 取完整层级（含内部孔洞轮廓），本周零件检测用前者更简单。
- 面积过滤：`cv2.contourArea(cnt)` 小于某阈值的大概率是噪点，阈值怎么定——拍一张只有背景没有目标的图，看最大噪声轮廓面积，阈值取它的 2-3 倍。
- 外接矩形 `cv2.boundingRect` 返回 `(x, y, w, h)`，适合描述「占用空间」；最小外接圆 `cv2.minEnclosingCircle` 返回 `(center, radius)`，适合圆形/近圆形零件（垫片、密封圈）更贴合实际形状。
- 资料：https://docs.opencv.org/4.x/d4/d73/tutorial_py_contours_begin.html 、https://docs.opencv.org/4.x/dd/d49/tutorial_py_contour_features.html

## 6. 执行步骤

### Step 1 · 轮廓查找 + 筛选

`src/visionlab/imaging/contours.py`：

```python
import argparse
import logging

import cv2
import numpy as np

from ..logging_setup import setup_logging
from .io_utils import read_image, save_image

log = logging.getLogger(__name__)


def find_filtered_contours(binary: np.ndarray, min_area: float = 200.0) -> list[np.ndarray]:
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    kept = [c for c in contours if cv2.contourArea(c) >= min_area]
    log.info("找到轮廓 %d 个，过滤(min_area=%.1f)后保留 %d 个", len(contours), min_area, len(kept))
    return kept


def annotate(original_bgr: np.ndarray, contours: list[np.ndarray]) -> np.ndarray:
    out = original_bgr.copy()
    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        cv2.rectangle(out, (x, y), (x + w, y + h), (0, 255, 0), 2)
        (cx, cy), radius = cv2.minEnclosingCircle(cnt)
        cv2.circle(out, (int(cx), int(cy)), int(radius), (0, 0, 255), 2)
        log.info(
            "轮廓面积=%.1f 外接矩形=(%d,%d,%d,%d) 外接圆半径=%.1f",
            cv2.contourArea(cnt), x, y, w, h, radius,
        )
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary", required=True, help="二值图路径（Week06 的输出）")
    parser.add_argument("--original", required=True, help="原图路径，用于画标注")
    parser.add_argument("--min-area", type=float, default=200.0)
    parser.add_argument("--dst", required=True)
    args = parser.parse_args()
    setup_logging()

    binary = cv2.imread(args.binary, cv2.IMREAD_GRAYSCALE)
    original = read_image(args.original)
    contours = find_filtered_contours(binary, args.min_area)
    annotated = annotate(original, contours)
    save_image(annotated, args.dst)


if __name__ == "__main__":
    main()
```

### Step 2 · 批量验证

```bash
for f in data/sample_outputs/morph/*; do
  name=$(basename "$f")
  poetry run python -m visionlab.imaging.contours \
    --binary "$f" --original data/sample.jpg \
    --min-area 200 \
    --dst "data/sample_outputs/contours/${name}"
done
```

检查日志里「过滤后保留」的轮廓数是否符合预期（每张图里应该对应实际放了几个零件）；如果噪声轮廓没被过滤掉，提高 `--min-area`；如果目标轮廓被过滤掉了，降低 `--min-area` 或回头检查 Week06 形态学参数。

### Step 3 · 单测 + 笔记 + 提交

`tests/test_contours.py`：

```python
import numpy as np

from visionlab.imaging.contours import find_filtered_contours


def test_min_area_filters_small_noise():
    binary = np.zeros((200, 200), dtype=np.uint8)
    binary[20:25, 20:25] = 255     # 小噪点，面积 ~25
    binary[80:150, 80:150] = 255   # 大目标，面积 ~4900
    contours = find_filtered_contours(binary, min_area=200)
    assert len(contours) == 1
```

`docs/notes/week07.md` 写 `RETR_EXTERNAL` vs `RETR_TREE` 的区别和本周选择原因。

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week07): contour detection + area filter + bounding box/circle annotation"
git push
```
