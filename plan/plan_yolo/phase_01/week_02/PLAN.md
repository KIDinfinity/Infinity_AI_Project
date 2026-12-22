# Week 02 PLAN · Python 类型注解 + numpy + 图像矩阵（Phase01 · 第1月 · 第2周）

## 0. 本周只做一件事

给 Week01 脚手架里的函数补上类型注解；写一组 numpy 练习脚本（索引/切片/广播/reshape）；用 OpenCV 读一张真实图片，逐条打印并解释 `shape`/`dtype`/通道顺序。

不碰：颜色空间转换、直方图、ROI（Week03）；任何滤波/阈值算法（Week05 起）。

## 1. 资产锚点

- 支撑后续所有 OpenCV 脚本的工程规范基础（TARGET.md「绝对不能砍掉」清单：OpenCV 基础 + Python 脚手架）。
- 本周之后多出来的东西：`src/visionlab/numpy_basics.py`（可独立运行的练习脚本，带断言自检）+ `src/visionlab/image_inspect.py`（打印并解释任意图片的矩阵信息）+ Week01 所有公共函数补齐类型注解。

## 2. 起点（前置确认）

```bash
cd ~/lab/vision-lab
poetry run pytest -q                      # Week01 的测试应全部通过
poetry run python -m visionlab.demo       # 确认脚手架仍可运行
poetry add --group dev mypy               # 为本周类型检查准备
```

## 3. 验收清单

- [ ] `src/visionlab/config.py`、`logging_setup.py`、`demo.py` 中所有函数参数/返回值都有类型注解（含 `np.ndarray`、`Path`、`None` 等）
- [ ] `poetry run mypy src/visionlab` 无报错（或仅剩已知且记录原因的 `# type: ignore`）
- [ ] `poetry run python -m visionlab.numpy_basics` 跑完无断言失败，且每个练习都打印一行说明（索引结果/广播后的 shape 等）
- [ ] `poetry run python -m visionlab.image_inspect data/sample.jpg` 输出：`shape`、`dtype`、是否彩色、通道顺序（BGR）、单像素值示例、取一个 ROI 区域的 shape
- [ ] 能用自己的话写 3–5 句话解释「为什么 OpenCV 读图是 BGR 不是 RGB」「shape 的三个维度分别是什么」（写进 `docs/notes/week02.md`）
- [ ] `poetry run pytest -q` 新增 numpy 相关单测通过
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 60min | P0 | 现有代码补类型注解 + 跑 mypy 修复 |
| 工作日晚 ×1 | 90min | P0 | numpy 练习脚本：索引/切片/广播 |
| 工作日晚 ×1 | 60min | P0 | numpy 练习脚本：reshape/dtype 转换 |
| 周末 ×1 | 90min | P0 | image_inspect 脚本 + 真实图片验证 |
| 周末 ×1 | 60min | P1 | 笔记 `docs/notes/week02.md` + 单测 + 推送 |

时间不足时最低保留：类型注解 + numpy 索引/切片练习 + image_inspect 跑通一次。

## 5. 本周学习要点

- 类型注解不是装饰品：`def load(path: str) -> "Settings"` 让 IDE/mypy 能在调用处就发现传错类型，比运行时报错更早发现问题。
- numpy 广播规则：从末尾维度开始比较，维度相同或其中一个为 1 才能广播；`img[:, :, 0]` 这种切片不拷贝数据（视图），修改会影响原数组，需要 `.copy()` 才安全。
- OpenCV 默认用 **BGR** 通道顺序读图（历史遗留），和 matplotlib/PIL 的 RGB 相反，拿去可视化前要 `cv2.cvtColor(img, cv2.COLOR_BGR2RGB)`。
- `img.shape` 对彩色图是 `(H, W, C)`，灰度图是 `(H, W)`（没有第三维）；`dtype=uint8` 意味着像素值范围 0–255，做数学运算前要注意溢出（`uint8` 相加会回绕）。
- 资料：https://numpy.org/doc/stable/user/basics.broadcasting.html 、https://numpy.org/doc/stable/user/basics.indexing.html 、https://docs.opencv.org/4.x/d6/d6d/tutorial_mat_the_basic_image_container.html 、https://mypy.readthedocs.io/en/stable/getting_started.html

## 6. 执行步骤

### Step 1 · 补类型注解 + mypy

```bash
cd ~/lab/vision-lab
poetry run mypy src/visionlab   # 先看报什么错
```

逐个文件补注解（示例，`config.py` 的 `load`）：

```python
@classmethod
def load(cls, path: str = "configs/default.yaml") -> "Settings":
    ...
```

直到 `poetry run mypy src/visionlab` 干净或仅剩少量可解释的 ignore。

### Step 2 · numpy 练习脚本

`src/visionlab/numpy_basics.py`：

```python
import numpy as np


def exercise_indexing() -> None:
    arr = np.arange(24).reshape(4, 6)
    row = arr[1, :]
    col = arr[:, 2]
    sub = arr[1:3, 2:5]
    print(f"原数组 shape={arr.shape}")
    print(f"第1行: {row}")
    print(f"第2列: {col}")
    print(f"子块(1:3, 2:5) shape={sub.shape}:\n{sub}")
    assert row.shape == (6,)
    assert sub.shape == (2, 3)


def exercise_broadcasting() -> None:
    img = np.zeros((4, 4, 3), dtype=np.uint8)
    bias = np.array([10, 20, 30], dtype=np.uint8)  # 对应 B, G, R 三通道
    out = img + bias  # (4,4,3) + (3,) 广播成功
    print(f"广播后 shape={out.shape}, 单像素={out[0, 0]}")
    assert out.shape == img.shape
    assert tuple(out[0, 0]) == (10, 20, 30)


def exercise_reshape_and_dtype() -> None:
    flat = np.arange(12, dtype=np.uint8)
    reshaped = flat.reshape(3, 4)
    as_float = reshaped.astype(np.float32) / 255.0
    print(f"reshape: {reshaped.shape}, 转 float32 范围: [{as_float.min()}, {as_float.max()}]")
    assert reshaped.shape == (3, 4)
    assert as_float.dtype == np.float32


def main() -> None:
    exercise_indexing()
    exercise_broadcasting()
    exercise_reshape_and_dtype()
    print("全部 numpy 练习通过")


if __name__ == "__main__":
    main()
```

```bash
poetry run python -m visionlab.numpy_basics
```

### Step 3 · image_inspect 脚本

`src/visionlab/image_inspect.py`：

```python
import argparse
import logging

import cv2
import numpy as np

from .logging_setup import setup_logging

log = logging.getLogger(__name__)


def inspect(path: str) -> None:
    img: np.ndarray = cv2.imread(path)
    if img is None:
        raise FileNotFoundError(f"无法读取图片: {path}")

    is_color = img.ndim == 3
    log.info("路径=%s", path)
    log.info("shape=%s dtype=%s 彩色=%s", img.shape, img.dtype, is_color)
    if is_color:
        log.info("通道顺序: BGR（OpenCV 默认），示例像素 (0,0)=%s", tuple(img[0, 0]))
    roi = img[0:50, 0:50]
    log.info("ROI[0:50,0:50] shape=%s", roi.shape)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("path")
    args = parser.parse_args()
    setup_logging(level="INFO")
    inspect(args.path)


if __name__ == "__main__":
    main()
```

```bash
# 没有真实样品图时，先生成一张占位图用于验证脚本
poetry run python -c "import cv2, numpy as np; cv2.imwrite('data/sample.jpg', np.random.randint(0,255,(480,640,3),dtype=np.uint8))"
poetry run python -m visionlab.image_inspect data/sample.jpg
```

### Step 4 · 笔记 + 单测 + 提交

`docs/notes/week02.md` 写 3–5 句解释（BGR 原因、shape 三维含义、dtype 溢出注意点）。

`tests/test_numpy_basics.py`：

```python
from visionlab.numpy_basics import (
    exercise_broadcasting,
    exercise_indexing,
    exercise_reshape_and_dtype,
)


def test_exercises_run_without_error():
    exercise_indexing()
    exercise_broadcasting()
    exercise_reshape_and_dtype()
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week02): type hints + numpy basics + image inspect"
git push
```
