# Week 10 PLAN · 模板匹配（Phase01 · 第3月 · 第2周）

## 0. 本周只做一件事

做一个工件模板（从样品图裁出的局部图），写归一化模板匹配脚本，验证能在新拍的图里稳定找到工件位置。

不碰：相机采集脚本标准化（Week11）。本周模板匹配先在静态已有图片上验证，不接相机实时流程。

## 1. 资产锚点

- 直接支撑 Week11 的相机采集 + 定位脚本（phase_01 week_10 README）。
- 本周之后多出来的东西：`src/visionlab/imaging/template_match.py` + `data/templates/` 下的模板图 + 定位结果可视化。

## 2. 起点（前置确认）

```bash
cd ~/lab/vision-lab
poetry run pytest -q
mkdir -p data/templates
```

## 3. 验收清单

- [ ] 用 Week03 的 roi 脚本从一张样品图裁出一个有代表性的局部区域，存为 `data/templates/part_template.jpg`
- [ ] `src/visionlab/imaging/template_match.py` 实现 `match_template(scene, template) -> (top_left, score)`，使用 `cv2.TM_CCOEFF_NORMED`
- [ ] 对 ≥5 张「同一工件在图中不同位置」的新照片跑模板匹配，输出位置框 + 匹配分数，全部定位正确（框住实际工件位置）
- [ ] 对 1 张「图中没有该工件」的照片跑匹配，验证匹配分数明显偏低（脚本打印分数，并给出一个经验阈值如 0.6，低于阈值判定「未找到」）
- [ ] 记录模板匹配的已知局限（旋转/缩放敏感）：对同一工件做一次人为旋转 45° 的测试，观察匹配分数下降，写进笔记而不是试图在本周解决
- [ ] `tests/test_template_match.py` 覆盖：模板从场景图自身裁剪出来时，匹配位置应该精确等于裁剪坐标
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 45min | P0 | 裁模板图 + 拍摄多个位置的新照片 |
| 工作日晚 ×1 | 75min | P0 | 模板匹配函数 + 位置框可视化 |
| 工作日晚 ×1 | 60min | P0 | 阈值判定「找到/未找到」逻辑 |
| 周末 ×1 | 60min | P0 | 批量验证 5+ 张照片 + 旋转敏感性测试 |
| 周末 ×1 | 45min | P1 | 单测 + 笔记 + 推送 |

时间不足时最低保留：模板匹配函数跑通 + 至少 3 张照片验证定位正确（旋转敏感性测试和未找到阈值可延后）。

## 5. 本周学习要点

- `cv2.matchTemplate(scene_gray, template_gray, cv2.TM_CCOEFF_NORMED)` 返回一张「相关性得分图」，用 `cv2.minMaxLoc` 找最大值位置就是最佳匹配左上角坐标，分数范围 -1 到 1，越接近 1 匹配越好。
- 归一化方法（`_NORMED` 后缀）对光照亮度变化有一定鲁棒性，比不归一化的方法稳定，是模板匹配的默认优选。
- 模板匹配的致命局限：对旋转和缩放不鲁棒——模板必须和场景中目标的朝向、大小基本一致才能匹配上；真实产线如果工件摆放角度不固定，需要多角度模板库或换用更鲁棒的特征匹配方法（ORB/SIFT，不在本周范围）。
- 判断「场景里到底有没有这个模板」不能只看位置，还要看分数：设一个经验阈值（如 0.6），低于阈值即使给出了坐标也应该判定为「未找到」，避免误报。
- 资料：https://docs.opencv.org/4.x/d4/dc6/tutorial_py_template_matching.html

## 6. 执行步骤

### Step 1 · 制作模板

```bash
# 先看一下样品图尺寸，确定裁剪框坐标
poetry run python -m visionlab.image_inspect data/sample.jpg
poetry run python -m visionlab.imaging.roi --src data/sample.jpg --box 100,100,150,150 --dst data/templates/part_template.jpg
```

用相机对同一工件在画面不同位置、不同背景角落各拍 5 张新照片，存入 `data/samples/template_test/`。

### Step 2 · 模板匹配函数

`src/visionlab/imaging/template_match.py`：

```python
import argparse
import logging

import cv2
import numpy as np

from ..logging_setup import setup_logging
from .io_utils import read_image, save_image

log = logging.getLogger(__name__)


def match_template(scene_gray: np.ndarray, template_gray: np.ndarray) -> tuple[tuple[int, int], float]:
    result = cv2.matchTemplate(scene_gray, template_gray, cv2.TM_CCOEFF_NORMED)
    _min_val, max_val, _min_loc, max_loc = cv2.minMaxLoc(result)
    return max_loc, float(max_val)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scene", required=True)
    parser.add_argument("--template", required=True)
    parser.add_argument("--dst", required=True)
    parser.add_argument("--threshold", type=float, default=0.6)
    args = parser.parse_args()
    setup_logging()

    scene = read_image(args.scene)
    template = read_image(args.template)
    scene_gray = cv2.cvtColor(scene, cv2.COLOR_BGR2GRAY)
    template_gray = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
    h, w = template_gray.shape

    top_left, score = match_template(scene_gray, template_gray)
    found = score >= args.threshold
    log.info("匹配分数=%.3f 阈值=%.2f 判定=%s 位置=%s", score, args.threshold,
              "找到" if found else "未找到", top_left)

    out = scene.copy()
    if found:
        bottom_right = (top_left[0] + w, top_left[1] + h)
        cv2.rectangle(out, top_left, bottom_right, (0, 255, 0), 2)
        cv2.putText(out, f"score={score:.2f}", (top_left[0], max(top_left[1] - 10, 10)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    save_image(out, args.dst)


if __name__ == "__main__":
    main()
```

### Step 3 · 批量验证 + 边界case

```bash
for f in data/samples/template_test/*; do
  name=$(basename "$f")
  poetry run python -m visionlab.imaging.template_match \
    --scene "$f" --template data/templates/part_template.jpg \
    --dst "data/sample_outputs/template_match/${name}"
done

# 空场景（没有目标工件）
poetry run python -m visionlab.imaging.template_match --scene data/samples/empty_scene.jpg --template data/templates/part_template.jpg --dst /tmp/empty.jpg

# 旋转测试（用图像编辑工具或 cv2 手动旋转45度后保存一张测试图）
```

把旋转测试的分数记录进 `docs/notes/week10.md`，说明局限性和应对思路（未来可能需要多角度模板或特征点匹配）。

### Step 4 · 单测 + 提交

`tests/test_template_match.py`：

```python
import numpy as np

from visionlab.imaging.template_match import match_template


def test_match_finds_exact_crop_location():
    scene = np.random.randint(0, 255, (200, 200), dtype=np.uint8)
    template = scene[50:100, 60:120].copy()
    (x, y), score = match_template(scene, template)
    assert (x, y) == (60, 50)
    assert score > 0.99
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week10): normalized template matching + localization validation"
git push
```
