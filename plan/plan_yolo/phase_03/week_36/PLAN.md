# Week 36 PLAN · 项目2 交付（Phase03 · 第9月 · 第4周）

## 0. 本周只做一件事

把 YOLO+OpenVINO 推理接入 Web 服务，输出缺陷报表，完善交付包模板（模型/参数配置/看板/文档），完成项目2正式交付。

不碰：任何新算法开发。本周是整合交付周。

## 1. 资产锚点

- M3（Q3 末）里程碑：项目2【表面缺陷检测系统】完工（TARGET.md + phase_03 README）。
- 本周之后多出来的东西：`defect-detect` 的 FastAPI 服务 + Docker 打包 + `docs/demo/project2-demo.md` + Q3 复盘。

## 2. 起点（前置确认）

```bash
cd ~/lab/defect-detect
poetry run pytest -q
ls docs/reports/   # 确认 Week32/35 报告都在
```

## 3. 验收清单

- [ ] 复用 Week21-24（项目1）的 FastAPI+SQLite+Docker 模式，搭建 `/detect` 接口：上传图片 → OpenVINO 推理 → 返回缺陷位置+类型+置信度，结果写入 SQLite
- [ ] Web 看板展示缺陷检测历史记录（复用 Week23 的看板模式），能看到检测框标注图、缺陷类型统计
- [ ] `docker compose up` 一键启动整套服务（API+看板+数据库），OpenVINO 依赖在容器内正常工作（注意 OpenVINO 的 Docker 基础镜像或 pip 安装方式）
- [ ] README.md 补齐：项目简介、架构图、一键启动说明
- [ ] `docs/reports/` 汇总齐全：传统vs AI对比报告（Week32）+ 漏检误检指标（Week31）+ 推理延迟报告（Week35）
- [ ] 能用 2-3 句话清晰说明方案取舍边界（写入 README 或 demo 文档）：什么场景该用传统视觉、什么场景该用本项目的 AI 方案
- [ ] 录制 2-3 分钟演示视频
- [ ] 向意向商家同步项目2 进度（哪怕只是文字+截图），记录到 `docs/biz/outreach.md`
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 90min | P0 | FastAPI /detect 接口 + SQLite 持久化 |
| 工作日晚 ×1 | 75min | P0 | Web 看板（复用 Week23 模式） |
| 工作日晚 ×1 | 75min | P0 | Dockerfile + docker-compose（处理 OpenVINO 依赖） |
| 周末 ×1 | 60min | P0 | README + 报告汇总 + 演示视频 |
| 周末 ×1 | 30min | P1 | 商家进度同步 + 推送 |

时间不足时最低保留：/detect 接口跑通 + Docker 一键启动 + README 架构说明（看板和演示视频可以简化但不要完全跳过）。

## 5. 本周学习要点

- 项目2 和项目1 共享「FastAPI+SQLite+Docker+Web看板」的工程模式——这正是 TARGET.md 强调的「Python脚手架/FastAPI/Docker/Web看板是你的差异化优势」，复用这套模式能大幅节省本周开发时间，把精力留给 AI 相关的核心逻辑。
- OpenVINO 在 Docker 容器内运行需要注意基础镜像的系统依赖（和 OpenCV 类似，可能需要额外的系统库），优先选择官方维护的 OpenVINO Docker 基础镜像或在 Dockerfile 里显式安装所需依赖，减少排错时间。
- 给客户/面试官讲清楚「方案取舍边界」比展示技术深度更重要：能够准确判断什么场景用什么方案，体现的是工程判断力和成本意识，这是初级工程师和有经验工程师的分水岭之一。
- 资料：复用 Week21-24（phase_02）已学的 FastAPI/Docker 知识，OpenVINO Docker 部署参考 https://docs.openvino.ai/2024/get-started/install-openvino/install-openvino-docker.html

## 6. 执行步骤

### Step 1 · FastAPI /detect 接口 + 持久化

复用 Week22 的 `db.py` 模式，新建 `DefectRecord` 表（字段：id、created_at、image_path、detections_json、defect_count）。

`src/defectdetect/api/main.py`（骨架，复用 Week21-23 代码结构）：

```python
import json
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np
from fastapi import Depends, FastAPI, File, UploadFile
from sqlalchemy.orm import Session

from ..db import DefectRecord, get_db, init_db
from ..openvino_infer import infer

app = FastAPI(title="defect-detect API")
init_db()

MODEL_XML = "models/openvino_ir/defect_yolo.xml"


@app.post("/detect")
async def detect_endpoint(file: UploadFile = File(...), db: Session = Depends(get_db)) -> dict:
    data = await file.read()
    save_path = Path("data/captures") / f"{datetime.utcnow():%Y%m%d_%H%M%S}_{file.filename}"
    save_path.parent.mkdir(parents=True, exist_ok=True)
    save_path.write_bytes(data)

    detections = infer(MODEL_XML, str(save_path))

    record = DefectRecord(
        image_path=str(save_path),
        detections_json=json.dumps(detections),
        defect_count=len(detections),
    )
    db.add(record)
    db.commit()

    return {"id": record.id, "defect_count": len(detections), "detections": detections}
```

### Step 2 · Web 看板（复用 Week23 模式）

同样用 Jinja2 展示检测历史，表格增加「缺陷数量」「缺陷类型分布」列，可选在图片上叠加检测框（用 OpenCV 画框后保存一份标注图供看板展示）。

### Step 3 · Dockerfile + compose

```dockerfile
FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
RUN pip install poetry
COPY pyproject.toml poetry.lock* ./
RUN poetry config virtualenvs.create false && poetry install --no-root --only main
COPY . .
RUN poetry install --only main

EXPOSE 8001
CMD ["uvicorn", "defectdetect.api.main:app", "--host", "0.0.0.0", "--port", "8001"]
```

```yaml
services:
  defect-detect:
    build: .
    ports:
      - "8001:8001"
    volumes:
      - ./data:/app/data
      - ./models:/app/models
    restart: unless-stopped
```

```bash
docker compose build
docker compose up -d
curl -F "file=@data/test_holdout/t1.jpg" http://localhost:8001/detect
```

### Step 4 · README + 报告汇总 + 演示视频 + 商家同步

README 架构图区块：

```markdown
## 架构
相机拍照/导入 → [FastAPI /detect] → OpenVINO推理(YOLO) → 缺陷位置/类型
→ [SQLite持久化] → [Web看板展示]

## 方案边界
形状/尺寸类缺陷优先使用项目1的传统视觉方案（成本低、速度快、结果可解释）；
复杂纹理/颜色细微差异类缺陷使用本项目的AI检测方案。
```

整理 `docs/reports/` 全部报告链接到 README；录制演示视频；向商家同步项目2截图+进度，更新 `docs/biz/outreach.md`。

### Step 5 · 提交

```bash
git add -A
git commit -m "feat(week36): project2 delivery - FastAPI+OpenVINO detection service, dashboard, docker packaging"
git push
```
