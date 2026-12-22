# Week 21 PLAN · FastAPI 接口（Phase02 · 第6月 · 第1周）

## 0. 本周只做一件事

把标定、透视变换、测量能力封装成 FastAPI 服务，提供「上传图片 → 返回测量结果」的接口，用自动化测试验证接口可调通。

不碰：SQLite 持久化（Week22）、Web 看板（Week23）。本周接口只做「请求进来、算完、返回结果」，不存历史记录。

## 1. 资产锚点

- 项目1 工程化封装的第一步（phase_02 week_21 README）。
- 本周之后多出来的东西：`src/dimmeasure/api/`（FastAPI app）+ 可用 curl/pytest 调通的 `/measure` 接口。

## 2. 起点（前置确认）

```bash
cd ~/lab/dim-measure
poetry add fastapi "uvicorn[standard]" python-multipart httpx
poetry run pytest -q
```

## 3. 验收清单

- [ ] `src/dimmeasure/api/main.py` 提供 `POST /measure` 接口：接收上传图片文件 + 查询参数（`nominal_od`, `tolerance`），返回 JSON（外径/内径测量值、OK/NG、偏差量）
- [ ] `GET /health` 健康检查接口，返回 200 + 标定参数状态（已加载/未加载）
- [ ] `poetry run uvicorn dimmeasure.api.main:app --reload` 能启动，`curl -F "file=@data/samples/gaskets/sample1.jpg" "http://localhost:8000/measure?nominal_od=20.0&tolerance=0.5"` 返回预期 JSON
- [ ] 接口对异常输入有合理处理：非图片文件返回 400、找不到轮廓返回 422 + 明确错误信息，而不是 500 崩溃
- [ ] `tests/test_api.py` 用 FastAPI `TestClient` 覆盖正常请求和至少 1 个异常请求场景
- [ ] API 自动生成文档 `http://localhost:8000/docs` 可正常访问并看到接口说明
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 75min | P0 | FastAPI app 骨架 + /health 接口 |
| 工作日晚 ×1 | 90min | P0 | /measure 接口（复用 Week19 measure 逻辑） |
| 工作日晚 ×1 | 60min | P0 | 异常处理（非图片、无轮廓等场景） |
| 周末 ×1 | 60min | P0 | TestClient 单测 |
| 周末 ×1 | 30min | P1 | 推送 |

时间不足时最低保留：/measure 接口正常路径跑通 + 至少 1 个异常处理分支，TestClient 覆盖可以只写正常场景。

## 5. 本周学习要点

- FastAPI 的 `UploadFile` 类型配合 `File(...)` 可以直接接收上传文件，读出字节流后用 `cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)` 转成 OpenCV 图像，不需要先存磁盘。
- 用 `HTTPException(status_code=422, detail="...")` 主动抛出业务异常，比让算法异常直接冒泡成 500 更利于前端/客户端处理错误提示。
- `TestClient`（基于 httpx）可以在不真正启动服务器的情况下模拟 HTTP 请求测试接口，是 FastAPI 项目标准测试方式。
- 接口设计要考虑「客户端只关心结果，不关心内部实现」：返回字段命名清晰（`outer_diameter_mm`、`is_ok`、`deviation_mm`），不要直接暴露内部变量名。
- 资料：https://fastapi.tiangolo.com/tutorial/request-files/ 、https://fastapi.tiangolo.com/tutorial/testing/ 、https://fastapi.tiangolo.com/tutorial/handling-errors/

## 6. 执行步骤

### Step 1 · FastAPI app 骨架

`src/dimmeasure/api/__init__.py`（空文件）、`src/dimmeasure/api/main.py`：

```python
import logging

import cv2
import numpy as np
from fastapi import FastAPI, File, HTTPException, Query, UploadFile

from ..calib_store import load_calib
from ..logging_setup import setup_logging
from ..measure import binarize, judge_tolerance, measure_od_id
from ..undistort import undistort

log = logging.getLogger(__name__)
setup_logging()

app = FastAPI(title="dim-measure API")

CALIB_PATH = "configs/calib_params.json"
SCALE_PATH = "configs/pixel_scale.json"

_calib = None
try:
    _calib = load_calib(CALIB_PATH)
except Exception as exc:  # noqa: BLE001
    log.warning("标定参数加载失败: %s", exc)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "calib_loaded": _calib is not None}


@app.post("/measure")
async def measure_endpoint(
    file: UploadFile = File(...),
    nominal_od: float = Query(...),
    tolerance: float = Query(...),
) -> dict:
    if _calib is None:
        raise HTTPException(status_code=500, detail="标定参数未加载，请先完成标定")

    data = await file.read()
    arr = np.frombuffer(data, np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        raise HTTPException(status_code=400, detail="无法解析图片文件")

    import json
    scale = json.loads(open(SCALE_PATH).read())["mm_per_pixel"]

    img = undistort(img, _calib.K_array(), _calib.dist_array())
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    binary = binarize(gray)
    try:
        result = measure_od_id(binary, scale)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    ok, detail = judge_tolerance(result["outer_diameter_mm"], nominal_od, tolerance)
    return {
        "outer_diameter_mm": round(result["outer_diameter_mm"], 3),
        "inner_diameter_mm": round(result["inner_diameter_mm"], 3) if result["inner_diameter_mm"] else None,
        "is_ok": ok,
        "detail": detail,
    }
```

### Step 2 · 本地启动 + curl 验证

```bash
poetry run uvicorn dimmeasure.api.main:app --reload --port 8000
# 另开终端
curl -F "file=@data/samples/gaskets/sample1.jpg" "http://localhost:8000/measure?nominal_od=20.0&tolerance=0.5"
curl http://localhost:8000/health
# 打开浏览器访问 http://localhost:8000/docs 确认接口文档
```

### Step 3 · 异常场景验证

```bash
# 非图片文件
echo "not an image" > /tmp/fake.txt
curl -F "file=@/tmp/fake.txt" "http://localhost:8000/measure?nominal_od=20.0&tolerance=0.5"
```

### Step 4 · 单测 + 提交

`tests/test_api.py`：

```python
from fastapi.testclient import TestClient

from dimmeasure.api.main import app

client = TestClient(app)


def test_health_endpoint():
    resp = client.get("/health")
    assert resp.status_code == 200


def test_measure_rejects_non_image():
    resp = client.post(
        "/measure?nominal_od=20.0&tolerance=0.5",
        files={"file": ("fake.txt", b"not an image", "text/plain")},
    )
    assert resp.status_code == 400
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week21): FastAPI measurement endpoint + error handling"
git push
```
