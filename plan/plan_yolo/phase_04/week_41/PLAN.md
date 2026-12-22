# Week 41 PLAN · 能力整合（Phase04 · 第11月 · 第1周）

## 0. 本周只做一件事

把项目1（尺寸测量）和项目2（缺陷检测）的真实能力接入 Week40 的产线模拟框架，替换掉占位的 `simulate_inspection`，支持「测量模式/缺陷检测模式」切换。

不碰：Docker Compose 整体编排（Week42）。本周只做代码层面的能力整合，各服务先在本地分别跑。

## 1. 资产锚点

- 项目3 的核心能力整合点（phase_04 week_41 README）。
- 本周之后多出来的东西：`src/linestation/inspection_modes.py`（统一的检测模式接口）+ 可切换调用项目1/2 的实际逻辑。

## 2. 起点（前置确认）

```bash
cd ~/lab/line-station
poetry run pytest -q
ls ../dim-measure/src/dimmeasure/measure.py
ls ../defect-detect/src/defectdetect/openvino_infer.py
```

## 3. 验收清单

- [ ] 把 `dim-measure` 和 `defect-detect` 作为本地依赖加入 `line-station`（最简方式：`poetry add --editable ../dim-measure --editable ../defect-detect`，或先用 `sys.path` 手动引入验证可行性，再决定是否正式打包为可安装模块）
- [ ] `src/linestation/inspection_modes.py` 定义统一接口 `inspect(image_bytes, mode: Literal["measure", "defect"], **params) -> dict`，内部分别调用 `dimmeasure.measure` 和 `defectdetect.openvino_infer` 的逻辑，返回统一结构的结果（至少包含 `is_ok`、`detail`）
- [ ] `WorkOrder` 表增加 `inspection_mode` 字段，记录该工单用的是哪种检测模式
- [ ] 跑一次批次模拟，`--mode measure` 和 `--mode defect` 分别跑通，验证两种模式都能正确调用到对应项目的真实算法（不是占位逻辑）
- [ ] 处理两个项目依赖版本冲突问题（如都依赖 opencv-python 但版本不同），记录解决方式
- [ ] `tests/test_inspection_modes.py` 覆盖两种模式调用路径都能返回预期结构的结果（可用 mock 或真实小样本）
- [ ] `docs/notes/week41.md` 记录依赖整合过程中的坑（路径引用、版本冲突等）
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 90min | P0 | 依赖整合（editable install 或 sys.path 方式） |
| 工作日晚 ×1 | 90min | P0 | inspection_modes.py 统一接口实现 |
| 工作日晚 ×1 | 60min | P0 | 接入 simulator.py 替换占位逻辑 |
| 周末 ×1 | 60min | P0 | 两种模式分别跑批次验证 |
| 周末 ×1 | 30min | P1 | 单测 + 笔记 + 推送 |

时间不足时最低保留：统一接口能正确路由到两个项目的真实逻辑（哪怕只验证一种模式完整跑通，另一种模式记录到 backlog 下周继续）。

## 5. 本周学习要点

- 把两个独立项目的代码整合进第三个项目有几种方式：（1）本地 editable install（`pip install -e` / `poetry add --editable`），适合几个仓库都在本地开发阶段；（2）打包发布到私有 PyPI 源，适合团队协作或正式发布；（3）直接复制代码，简单但会导致后续修改不同步。本阶段用方式（1）最合适，兼顾开发便利性和依赖清晰度。
- 统一接口设计（`inspect(image_bytes, mode, **params) -> dict`）是一种适配器模式：调用方（产线模拟器）不需要关心具体是测量算法还是检测算法，只需要调用同一个函数、传不同的 mode 参数，内部实现对两个完全不同的底层系统做了统一封装，这是系统集成里常见且重要的设计手法。
- 多个独立项目各自演进依赖版本，整合时遇到版本冲突很常见（如 OpenCV 版本、PyTorch CPU/GPU 版本不一致）；处理方式包括统一升级到兼容版本、或在 poetry 里显式锁定版本范围，记录下解决过程本身就是有价值的工程经验。
- 资料：https://python-poetry.org/docs/cli/#add （`--editable` 参数说明）

## 6. 执行步骤

### Step 1 · 依赖整合

```bash
cd ~/lab/line-station
poetry add --editable ../dim-measure
poetry add --editable ../defect-detect
poetry run python -c "import dimmeasure, defectdetect; print('两个项目依赖均可导入')"
```

若版本冲突导致安装失败，检查三个项目的 `pyproject.toml` 里 `opencv-python`/`numpy` 等公共依赖版本，统一到兼容范围。

### Step 2 · 统一检测接口

`src/linestation/inspection_modes.py`：

```python
import json
import logging
from pathlib import Path
from typing import Literal

import cv2
import numpy as np

from dimmeasure.calib_store import load_calib
from dimmeasure.measure import binarize, judge_tolerance, measure_od_id
from dimmeasure.undistort import undistort
from defectdetect.openvino_infer import infer as defect_infer

log = logging.getLogger(__name__)

CALIB_PATH = "../dim-measure/configs/calib_params.json"
SCALE_PATH = "../dim-measure/configs/pixel_scale.json"
DEFECT_MODEL_XML = "../defect-detect/models/openvino_ir/defect_yolo.xml"


def inspect(image_bytes: bytes, mode: Literal["measure", "defect"], tmp_path: str = "/tmp/inspect_tmp.jpg",
            nominal_od: float = 20.0, tolerance: float = 0.5) -> dict:
    Path(tmp_path).write_bytes(image_bytes)

    if mode == "measure":
        calib = load_calib(CALIB_PATH)
        scale = json.loads(Path(SCALE_PATH).read_text())["mm_per_pixel"]
        img = cv2.imread(tmp_path)
        img = undistort(img, calib.K_array(), calib.dist_array())
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        binary = binarize(gray)
        result = measure_od_id(binary, scale)
        ok, detail = judge_tolerance(result["outer_diameter_mm"], nominal_od, tolerance)
        return {"mode": "measure", "is_ok": ok, "detail": detail, "raw": result}

    if mode == "defect":
        detections = defect_infer(DEFECT_MODEL_XML, tmp_path)
        is_ok = len(detections) == 0
        return {"mode": "defect", "is_ok": is_ok, "detail": f"检测到{len(detections)}个缺陷", "raw": detections}

    raise ValueError(f"不支持的模式: {mode}")
```

### Step 3 · 接入模拟器 + 验证

在 `simulator.py` 里把 `simulate_inspection()` 换成对 `inspection_modes.inspect(image_bytes, mode)` 的调用，`run_batch` 增加 `mode` 参数透传。

```bash
poetry run python -m linestation.simulator --batch-size 5 --interval 1 --mode measure
poetry run python -m linestation.simulator --batch-size 5 --interval 1 --mode defect
```

### Step 4 · 单测 + 提交

`tests/test_inspection_modes.py`：

```python
from unittest.mock import patch

from linestation.inspection_modes import inspect


def test_inspect_defect_mode_returns_expected_structure():
    with patch("linestation.inspection_modes.defect_infer", return_value=[]):
        result = inspect(b"fake", mode="defect")
        assert result["mode"] == "defect"
        assert result["is_ok"] is True
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week41): integrate project1/project2 capabilities via unified inspection interface"
git push
```
