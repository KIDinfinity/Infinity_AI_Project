# Week 16 PLAN · 标定参数持久化 + 验收（Phase02 · 第4月 · 第4周）

## 0. 本周只做一件事

把标定参数（内参/畸变系数/重投影误差/拍摄设备信息）整理成规范的持久化文件 + 加载/校验工具，向至少 1 家意向商家展示尺寸测量/公差判定能力的初步演示。

不碰：透视变换/像素当量（Week17-18）。本周止步于「标定能力闭环可复用」。

## 1. 资产锚点

- 月4里程碑：标定脚本 + 可复用标定参数（phase_02 week_16 README）。
- 本周之后多出来的东西：`configs/calib_params.json` 规范化（含元数据）+ `src/dimmeasure/calib_store.py`（加载/校验）+ 一次商家演示记录。

## 2. 起点（前置确认）

```bash
cd ~/lab/dim-measure
poetry run pytest -q
cat configs/calib_params.json
cat ../vision-lab/docs/biz/outreach.md   # phase_01 已触达的商家名单，复用做本周演示对象
```

## 3. 验收清单

- [ ] `configs/calib_params.json` 增加元数据字段：`camera_model`（佳能80D/富士X100VI）、`calibrated_at`（日期）、`image_size`、`square_size_mm`，不只是裸的 K/dist 数组
- [ ] `src/dimmeasure/calib_store.py` 提供 `load_calib(path) -> CalibParams`（pydantic 模型）+ 校验逻辑（`mean_reproj_error` 超过阈值时加载直接报错提醒重新标定）
- [ ] `poetry run python -m dimmeasure.calib_store --path configs/calib_params.json` 跑通，打印校验结果（PASS/FAIL + 具体数值）
- [ ] `poetry run python -m dimmeasure.undistort` 复用新的 `calib_store` 加载方式，确认 Week15 功能不受影响（跑一遍回归验证）
- [ ] 至少对 1 家意向商家做一次简短演示/讲解（可以是文字+截图发送，不强制视频通话），内容包含：标定校正前后对比图 + 「下个月会完成具体尺寸测量」的进度说明，记录到 `docs/biz/outreach.md`
- [ ] `tests/test_calib_store.py` 覆盖校验逻辑（误差超阈值应抛出异常或返回失败标记）
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 60min | P0 | calib_params.json 加元数据 + pydantic 模型 |
| 工作日晚 ×1 | 60min | P0 | 校验逻辑 + CLI |
| 工作日晚 ×1 | 45min | P0 | undistort 模块回归验证（复用新加载方式） |
| 周末 ×1 | 60min | P0 | 整理标定前后对比素材，向商家做简短演示/进度同步 |
| 周末 ×1 | 45min | P1 | 单测 + 推送 |

时间不足时最低保留：元数据+校验逻辑 + 至少同步 1 家商家进度（商家沟通优先级不能降，是副业线索保温动作）。

## 5. 本周学习要点

- 标定参数一旦加入项目代码库，就应该当作「有有效期的配置」而不是写死的常量：相机/镜头没变可以一直复用，但一旦挪动镜头焦距环、换镜头，必须重新标定——校验逻辑里加 `calibrated_at` 和校验阈值就是为了提醒这件事。
- pydantic 模型校验比裸 json 读取更安全：字段缺失、类型不对能在加载时就报错，而不是跑到标定应用的某一步才突然崩溃。
- 副业线索的「保温」很关键：第一次私信后不跟进，意向客户容易流失；哪怕项目没完全做完，阶段性同步进度（「校正后图像更准了，下个月出测量功能」）也能维持关系，比完全沉默强。
- 资料：复用 Week13-15 已学的标定知识，本周无新增外部资料。

## 6. 执行步骤

### Step 1 · 规范化标定参数文件

手动编辑或脚本补充 `configs/calib_params.json`，增加元数据层：

```json
{
  "camera_model": "Canon EOS 80D",
  "calibrated_at": "2026-xx-xx",
  "image_size": [1920, 1080],
  "square_size_mm": 22,
  "K": [[...]],
  "dist": [[...]],
  "mean_reproj_error": 0.42,
  "num_images_used": 16
}
```

### Step 2 · calib_store 模块

`src/dimmeasure/calib_store.py`：

```python
import argparse
import json
import logging

import numpy as np
from pydantic import BaseModel

from .logging_setup import setup_logging

log = logging.getLogger(__name__)

MAX_REPROJ_ERROR = 1.0


class CalibParams(BaseModel):
    camera_model: str
    calibrated_at: str
    image_size: tuple[int, int]
    square_size_mm: float
    K: list[list[float]]
    dist: list[list[float]]
    mean_reproj_error: float
    num_images_used: int

    def K_array(self) -> np.ndarray:
        return np.array(self.K)

    def dist_array(self) -> np.ndarray:
        return np.array(self.dist)


def load_calib(path: str) -> CalibParams:
    data = json.loads(open(path).read())
    return CalibParams(**data)


def validate(params: CalibParams) -> bool:
    ok = params.mean_reproj_error <= MAX_REPROJ_ERROR
    log.info(
        "标定校验: 误差=%.3f 阈值=%.1f 相机=%s 标定日期=%s -> %s",
        params.mean_reproj_error, MAX_REPROJ_ERROR, params.camera_model,
        params.calibrated_at, "PASS" if ok else "FAIL",
    )
    return ok


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", required=True)
    args = parser.parse_args()
    setup_logging()
    params = load_calib(args.path)
    validate(params)


if __name__ == "__main__":
    main()
```

```bash
poetry run python -m dimmeasure.calib_store --path configs/calib_params.json
```

### Step 3 · undistort 回归验证

把 `undistort.py` 的 `load_calib` 换成从 `calib_store.load_calib` 导入（取 `K_array()`/`dist_array()`），重跑 Week15 的命令确认输出一致。

### Step 4 · 商家进度同步

从 phase_01 `docs/biz/outreach.md` 挑 1-2 家回复积极的商家，发送校正前后对比图 + 简短文字说明项目进度，更新记录表格新增「Week16 进度同步」列。

### Step 5 · 单测 + 提交

`tests/test_calib_store.py`：

```python
from dimmeasure.calib_store import CalibParams, validate


def _params(err: float) -> CalibParams:
    return CalibParams(
        camera_model="test", calibrated_at="2026-01-01",
        image_size=(640, 480), square_size_mm=22,
        K=[[1, 0, 0], [0, 1, 0], [0, 0, 1]], dist=[[0, 0, 0, 0, 0]],
        mean_reproj_error=err, num_images_used=10,
    )


def test_validate_pass_under_threshold():
    assert validate(_params(0.5)) is True


def test_validate_fail_over_threshold():
    assert validate(_params(1.5)) is False
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week16): calibration params persistence + validation + biz progress sync"
git push
```
