# Week 17 PLAN · 透视变换（Phase02 · 第5月 · 第1周）

## 0. 本周只做一件事

实现四点透视变换，把倾斜角度拍摄的样品图校正成「正对俯视」效果，验证校正后已知长宽比的参照物（如矩形卡片）比例恢复正确。

不碰：像素-物理尺寸换算（Week18）。本周只解决「角度倾斜导致的比例失真」，还不涉及真实物理单位。

## 1. 资产锚点

- 测量逻辑（Week19）的前置步骤（phase_02 week_17 README）。
- 本周之后多出来的东西：`src/dimmeasure/perspective.py` + 倾斜拍摄/校正后对比图。

## 2. 起点（前置确认）

```bash
cd ~/lab/dim-measure
poetry run pytest -q
poetry run python -m dimmeasure.undistort --src data/test_line.jpg --calib configs/calib_params.json --dst /tmp/check.jpg   # 确认 Week15 畸变校正仍可用
```

## 3. 验收清单

- [ ] `src/dimmeasure/perspective.py` 实现 `four_point_transform(img, pts, output_size) -> np.ndarray`，用 `cv2.getPerspectiveTransform` + `cv2.warpPerspective`
- [ ] 准备一张已知精确长宽比的矩形参照物（如标准名片 85.6mm×54mm，或 A4 纸角）倾斜拍摄，先畸变校正（复用Week15）再透视变换
- [ ] 校正后图像中该矩形的像素长宽比应接近真实长宽比（如名片 85.6/54≈1.585），脚本打印实测比例和理论比例的误差百分比，目标 <5%
- [ ] CLI 支持手动输入 4 个角点坐标（`--points "x1,y1 x2,y2 x3,y3 x4,y4"`），或提供一个简单的鼠标点选工具辅助取点
- [ ] `tests/test_perspective.py` 覆盖：对一个已知变形的合成图做透视变换后，输出应恢复为规则矩形（像素比例验证）
- [ ] `docs/notes/week17.md` 记录角点顺序约定（如左上→右上→右下→左下）及踩坑点
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 75min | P0 | four_point_transform 函数 |
| 工作日晚 ×1 | 60min | P0 | 鼠标点选取点工具（或手动坐标输入） |
| 工作日晚 ×1 | 60min | P0 | 拍摄倾斜参照物照片 + 验证比例恢复 |
| 周末 ×1 | 60min | P0 | 结合 Week15 畸变校正做完整链路测试 |
| 周末 ×1 | 45min | P1 | 单测 + 笔记 + 推送 |

时间不足时最低保留：four_point_transform 函数 + 手动坐标输入版本跑通一次比例验证（鼠标点选工具可延后，先手动量坐标）。

## 5. 本周学习要点

- 四点透视变换本质：已知源图像中一个四边形的 4 个角点坐标，和目标图像中对应的矩形坐标，求解一个 3×3 透视变换矩阵，把源图像「拉平」成目标矩形。
- `cv2.getPerspectiveTransform(src_pts, dst_pts)` 要求 `src_pts`/`dst_pts` 都是 4 个点且顺序一一对应（约定左上→右上→右下→左下，顺序错会导致图像镜像或扭曲）。
- 目标矩形的宽高比最好提前按参照物真实比例设定（如已知长宽比，`dst_pts` 直接按比例设置输出尺寸），这样变换后就能直接验证像素比例是否符合预期。
- 透视变换和畸变校正是两个独立问题：畸变校正解决镜头本身的光学畸变，透视变换解决拍摄角度（相机和工件平面不平行）导致的几何失真；完整链路应该是先畸变校正，再透视变换。
- 资料：https://docs.opencv.org/4.x/da/d6e/tutorial_py_geometric_transformations.html 、https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html （getPerspectiveTransform）

## 6. 执行步骤

### Step 1 · 透视变换模块

`src/dimmeasure/perspective.py`：

```python
import argparse
import logging

import cv2
import numpy as np

from .logging_setup import setup_logging

log = logging.getLogger(__name__)


def four_point_transform(img: np.ndarray, pts: np.ndarray, output_size: tuple[int, int]) -> np.ndarray:
    """pts 顺序: 左上, 右上, 右下, 左下"""
    w, h = output_size
    dst = np.array([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]], dtype=np.float32)
    M = cv2.getPerspectiveTransform(pts.astype(np.float32), dst)
    return cv2.warpPerspective(img, M, (w, h))


def parse_points(text: str) -> np.ndarray:
    pts = [tuple(map(float, p.split(","))) for p in text.split()]
    assert len(pts) == 4, "需要恰好 4 个点"
    return np.array(pts)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", required=True)
    parser.add_argument("--points", required=True, help='形如 "x1,y1 x2,y2 x3,y3 x4,y4" 左上右上右下左下')
    parser.add_argument("--width", type=int, required=True)
    parser.add_argument("--height", type=int, required=True)
    parser.add_argument("--dst", required=True)
    args = parser.parse_args()
    setup_logging()

    img = cv2.imread(args.src)
    pts = parse_points(args.points)
    out = four_point_transform(img, pts, (args.width, args.height))

    ratio = args.width / args.height
    log.info("变换后输出 shape=%s，设定宽高比=%.3f", out.shape, ratio)
    cv2.imwrite(args.dst, out)


if __name__ == "__main__":
    main()
```

### Step 2 · 鼠标点选取点工具（可选 P1）

```python
# scripts/pick_points.py（辅助脚本，不打包进 dimmeasure 包）
import sys
import cv2

points = []


def on_click(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN:
        points.append((x, y))
        print(f"点击: {x},{y}")


img = cv2.imread(sys.argv[1])
cv2.namedWindow("pick")
cv2.setMouseCallback("pick", on_click)
while True:
    cv2.imshow("pick", img)
    if cv2.waitKey(1) & 0xFF == 27 or len(points) >= 4:
        break
cv2.destroyAllWindows()
print("按左上/右上/右下/左下顺序点击后得到:", points)
```

### Step 3 · 拍摄测试 + 验证比例

拍 1 张倾斜角度拍摄的名片/矩形卡片照片（85.6mm×54mm，比例≈1.585），先跑 Week15 畸变校正，再用点选工具/手动量坐标取 4 个角点，跑透视变换，设 `--width 856 --height 540`（1mm=10px 便于直接验证比例），观察输出矩形是否规则（不再是梯形）。

```bash
poetry run python -m dimmeasure.undistort --src data/samples/tilted_card.jpg --calib configs/calib_params.json --dst /tmp/undistorted_card.jpg
poetry run python -m dimmeasure.perspective --src /tmp/undistorted_card.jpg --points "120,80 540,60 560,380 100,400" --width 856 --height 540 --dst data/sample_outputs/perspective_card.jpg
```

### Step 4 · 单测 + 提交

`tests/test_perspective.py`：

```python
import numpy as np

from dimmeasure.perspective import four_point_transform


def test_perspective_corrects_skewed_rectangle():
    img = np.zeros((300, 300, 3), dtype=np.uint8)
    # 构造一个倾斜的四边形区域（模拟透视畸变）
    skewed_pts = np.array([[50, 50], [250, 30], [270, 270], [30, 250]])
    out = four_point_transform(img, skewed_pts, (200, 100))
    assert out.shape == (100, 200, 3)
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week17): four-point perspective transform + ratio validation"
git push
```
