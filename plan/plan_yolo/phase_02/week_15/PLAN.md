# Week 15 PLAN · 畸变校正（Phase02 · 第4月 · 第3周）

## 0. 本周只做一件事

用 Week14 求出的标定参数对新拍的样品图做畸变校正，对比校正前后效果（直线是否变直、边缘是否对齐），验证明显改善。

不碰：透视变换（Week17）。本周只解决镜头畸变，不处理拍摄角度倾斜问题。

## 1. 资产锚点

- 为 Week17 透视变换提供无畸变的输入图像（phase_02 week_15 README）。
- 本周之后多出来的东西：`src/dimmeasure/undistort.py` + 校正前后对比图。

## 2. 起点（前置确认）

```bash
cd ~/lab/dim-measure
poetry run pytest -q
cat configs/calib_params.json | head -5   # 确认 Week14 标定参数存在
```

## 3. 验收清单

- [ ] `src/dimmeasure/undistort.py` 实现 `undistort(img, K, dist) -> np.ndarray`，使用 `cv2.getOptimalNewCameraMatrix` + `cv2.undistort`（或 `cv2.initUndistortRectifyMap` + `remap`）
- [ ] CLI `poetry run python -m dimmeasure.undistort --src <图片> --calib configs/calib_params.json --dst <输出>` 跑通
- [ ] 拍 1 张画面中有长直线参照物（如直尺、矩形卡片边缘、桌面瓷砖缝）的照片，校正前后对比：校正前直线在画面边缘明显弯曲，校正后肉眼可见变直（截图留存对比证据）
- [ ] 用 `cv2.getOptimalNewCameraMatrix` 的 `alpha` 参数对比 0（裁掉黑边，保留全部有效像素）和 1（保留全部原始视野，边缘有黑边）两种效果，记录选用哪个及原因
- [ ] `tests/test_undistort.py` 覆盖校正后输出 shape 与设定的 `new_image_size` 一致
- [ ] `docs/notes/week15.md` 记录校正前后对比的定性观察 + alpha 参数选择理由
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 75min | P0 | undistort 函数 + CLI |
| 工作日晚 ×1 | 60min | P0 | 拍摄含直线参照物的测试照片 |
| 工作日晚 ×1 | 60min | P0 | 校正前后对比验证 + alpha 参数对比 |
| 周末 ×1 | 45min | P1 | 单测 + 笔记 + 推送 |

时间不足时最低保留：undistort 函数跑通 + 至少 1 组校正前后对比截图（alpha 参数对比可延后）。

## 5. 本周学习要点

- `cv2.undistort(img, K, dist)` 是「标定矩阵不变」的简化调用；更精细的做法是先用 `cv2.getOptimalNewCameraMatrix(K, dist, image_size, alpha)` 算一个新的相机矩阵，再用 `cv2.undistort(img, K, dist, None, new_K)`，可以控制保留多少视野。
- `alpha=0`：裁剪掉畸变校正后产生的黑边，只保留有效像素区域，但会损失一部分视野；`alpha=1`：保留全部原始视野，但校正后图像边缘会出现黑色区域。工业测量场景通常选 `alpha=0` 保证测量区域内都是有效像素。
- 验证畸变校正效果最直观的方法：画面里放一个已知是直线的物体（直尺、A4纸边缘），校正前这条线在画面边缘会因畸变呈现轻微弧形，校正后应该变直。
- `cv2.initUndistortRectifyMap` + `cv2.remap` 的组合在需要对同一批图反复处理时效率更高（映射表只算一次，复用于每一帧），比每次都调用 `cv2.undistort` 快，为后续 Week19+ 批量测量做准备。
- 资料：https://docs.opencv.org/4.x/dc/dbb/tutorial_py_calibration.html （Undistortion 部分）

## 6. 执行步骤

### Step 1 · undistort 模块

`src/dimmeasure/undistort.py`：

```python
import argparse
import json
import logging

import cv2
import numpy as np

from .logging_setup import setup_logging

log = logging.getLogger(__name__)


def load_calib(path: str) -> tuple[np.ndarray, np.ndarray]:
    data = json.loads(open(path).read())
    K = np.array(data["K"])
    dist = np.array(data["dist"])
    return K, dist


def undistort(img: np.ndarray, K: np.ndarray, dist: np.ndarray, alpha: float = 0.0) -> np.ndarray:
    h, w = img.shape[:2]
    new_K, roi = cv2.getOptimalNewCameraMatrix(K, dist, (w, h), alpha, (w, h))
    out = cv2.undistort(img, K, dist, None, new_K)
    if alpha == 0:
        x, y, rw, rh = roi
        out = out[y:y + rh, x:x + rw]
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", required=True)
    parser.add_argument("--calib", required=True)
    parser.add_argument("--alpha", type=float, default=0.0)
    parser.add_argument("--dst", required=True)
    args = parser.parse_args()
    setup_logging()

    K, dist = load_calib(args.calib)
    img = cv2.imread(args.src)
    out = undistort(img, K, dist, args.alpha)
    log.info("校正前 shape=%s 校正后 shape=%s", img.shape, out.shape)
    cv2.imwrite(args.dst, out)


if __name__ == "__main__":
    main()
```

### Step 2 · 拍摄测试照片 + 对比

拍 1 张画面中含直线参照物（直尺平放在画面边缘区域）的照片，分别跑：

```bash
poetry run python -m dimmeasure.undistort --src data/test_line.jpg --calib configs/calib_params.json --alpha 0 --dst data/sample_outputs/undistort_alpha0.jpg
poetry run python -m dimmeasure.undistort --src data/test_line.jpg --calib configs/calib_params.json --alpha 1 --dst data/sample_outputs/undistort_alpha1.jpg
```

原图 + 两张校正结果并排截图对比，记录观察到的直线变化、黑边情况。

### Step 3 · 单测 + 提交

`tests/test_undistort.py`：

```python
import numpy as np

from dimmeasure.undistort import undistort


def test_undistort_output_is_valid_image():
    img = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
    K = np.array([[500, 0, 320], [0, 500, 240], [0, 0, 1]], dtype=np.float64)
    dist = np.array([0.1, -0.05, 0, 0, 0], dtype=np.float64)
    out = undistort(img, K, dist, alpha=1.0)
    assert out.shape[2] == 3
    assert out.dtype == np.uint8
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week15): lens distortion correction + before/after comparison"
git push
```
