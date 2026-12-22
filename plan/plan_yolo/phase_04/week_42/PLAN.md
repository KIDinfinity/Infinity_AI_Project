# Week 42 PLAN · Docker 编排（Phase04 · 第11月 · 第2周）

## 0. 本周只做一件事

用 Docker Compose 把采集+检测+判定+看板+存储整套系统编排起来，一键拉起整个 line-station 服务（含对项目1/2依赖的处理）。

不碰：边界case测试（Week43）。本周只保证「能一键启动且跑通基础流程」。

## 1. 资产锚点

- 项目3 可交付性的关键一步（phase_04 week_42 README）。
- 本周之后多出来的东西：`line-station` 的 `Dockerfile` + `docker-compose.yml` + FastAPI 看板服务。

## 2. 起点（前置确认）

```bash
cd ~/lab/line-station
poetry run pytest -q
poetry run python -m linestation.simulator --batch-size 3 --interval 1 --mode measure   # 确认 Week41 整合可用
```

## 3. 验收清单

- [ ] 补齐 `line-station` 的 FastAPI 服务（`/batches`、`/batches/{batch_no}/summary`、看板页面），复用 Week21-23（项目1）的模式
- [ ] `Dockerfile` 需要正确打包项目1/2 的本地依赖（由于 Week41 用 editable install，容器构建时要么把三个项目代码都 COPY 进镜像，要么改为非 editable 的直接依赖；记录采用的方案及原因）
- [ ] `docker-compose.yml` 定义服务，正确挂载各项目的 `configs/`、`models/`、`data/` 目录（标定参数、YOLO模型、归档图片、数据库都需要持久化）
- [ ] `docker compose up` 一键启动后，API 健康检查、批次模拟触发、看板展示均正常工作
- [ ] 在容器内触发一次批次模拟（测量模式+缺陷模式各一次），验证结果正确写入持久化存储，重启容器后数据还在
- [ ] `tests/test_api.py`（或类似）覆盖 API 基本可用性
- [ ] `docs/notes/week42.md` 记录多项目依赖打包到单个镜像的方案选择和踩坑
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 90min | P0 | FastAPI 服务补齐（批次触发+查询接口） |
| 工作日晚 ×1 | 90min | P0 | Dockerfile 编写（处理多项目依赖打包） |
| 工作日晚 ×1 | 60min | P0 | docker-compose volume 挂载设计 |
| 周末 ×1 | 75min | P0 | 容器内完整验证 + 持久化测试 |
| 周末 ×1 | 30min | P1 | 笔记 + 推送 |

时间不足时最低保留：Dockerfile+compose 能构建启动成功 + 至少一次批次模拟在容器内跑通（持久化重启验证可以放在下周一起做）。

## 5. 本周学习要点

- editable install（`pip install -e`）依赖的是宿主机上项目源码的文件路径，这种方式不适合直接打进 Docker 镜像（容器内文件系统和宿主机是隔离的）；容器化时通常改为：把三个项目的源码都 `COPY` 进同一个镜像构建上下文，在镜像内用相对路径正确安装，或者更规范的做法是把 `dim-measure`/`defect-detect` 真正打包成 wheel 包再在 `line-station` 的 Dockerfile 里 `pip install` 这些 wheel。
- 多服务 docker-compose 的 volume 设计原则：所有「需要在容器重建后依然保留」的数据（标定参数、训练好的模型权重、历史检测数据库、归档图片）都必须挂载宿主机目录，容器本身应该是无状态的、可以随时重建替换的。
- 验证持久化最简单的方法：`docker compose down && docker compose up -d` 后检查数据是否还在，这是一个经常被忽略但非常重要的验收步骤，很多"看起来能跑"的 compose 配置实际上数据库每次重启都被清空。
- 资料：复用 Week24（phase_02）已学的 Docker Compose 知识，重点在于多项目依赖的打包策略。

## 6. 执行步骤

### Step 1 · FastAPI 服务骨架

`src/linestation/api/main.py`（骨架，复用项目1/2 的模式）：

```python
from fastapi import BackgroundTasks, FastAPI

from ..models import init_db
from ..simulator import run_batch, summarize

app = FastAPI(title="line-station API")
init_db()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/batches/trigger")
def trigger_batch(batch_size: int = 10, mode: str = "measure", background_tasks: BackgroundTasks = None) -> dict:
    batch_no = run_batch(batch_size, interval=1.0, mode=mode)
    return {"batch_no": batch_no, "summary": summarize(batch_no)}


@app.get("/batches/{batch_no}/summary")
def get_summary(batch_no: str) -> dict:
    return summarize(batch_no)
```

### Step 2 · Dockerfile（统一打包方案）

为简化，采用「单仓库多目录拷贝」方案：构建上下文设置为 `~/lab`（三个项目的共同父目录），Dockerfile 分别拷贝三个项目源码并逐一安装。

```dockerfile
FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
RUN pip install poetry

COPY dim-measure /app/dim-measure
COPY defect-detect /app/defect-detect
COPY line-station /app/line-station

RUN pip install /app/dim-measure /app/defect-detect
WORKDIR /app/line-station
RUN poetry config virtualenvs.create false && poetry install --no-root --only main

EXPOSE 8002
CMD ["uvicorn", "linestation.api.main:app", "--host", "0.0.0.0", "--port", "8002"]
```

```bash
cd ~/lab
docker build -f line-station/Dockerfile -t line-station:latest .
```

### Step 3 · docker-compose.yml

```yaml
services:
  line-station:
    build:
      context: .
      dockerfile: line-station/Dockerfile
    ports:
      - "8002:8002"
    volumes:
      - ./line-station/data:/app/line-station/data
      - ./dim-measure/configs:/app/dim-measure/configs
      - ./defect-detect/models:/app/defect-detect/models
    restart: unless-stopped
```

放在 `~/lab/docker-compose.yml`（三个项目的共同父目录），因为需要跨项目挂载。

```bash
cd ~/lab
docker compose build
docker compose up -d
curl -X POST "http://localhost:8002/batches/trigger?batch_size=3&mode=measure"
```

### Step 4 · 持久化验证

```bash
docker compose down
docker compose up -d
curl http://localhost:8002/health
# 检查之前触发的批次数据是否还能查到
```

### Step 5 · 提交

```bash
cd ~/lab/line-station
git add -A
git commit -m "feat(week42): docker compose orchestration integrating project1/2/3"
git push
```
