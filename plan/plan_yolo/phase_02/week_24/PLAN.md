# Week 24 PLAN · Docker 打包 + 项目1交付（Phase02 · 第6月 · 第4周）

## 0. 本周只做一件事

把整套系统（API+看板+SQLite）用 Docker Compose 一键拉起，补齐 README/架构图/演示视频/误差测试报告，完成项目1正式交付，同步固化报价单/POC模板。

不碰：任何新功能开发。本周是整合交付周，只做打包、文档、验收。

## 1. 资产锚点

- M2（Q2 末）里程碑：项目1【工业零件尺寸测量系统】完工（TARGET.md + phase_02 README）。
- 本周之后多出来的东西：`Dockerfile` + `docker-compose.yml` + `docs/demo/project1-demo.md` + `docs/biz/quote_template.md`。

## 2. 起点（前置确认）

```bash
cd ~/lab/dim-measure
poetry run pytest -q
poetry run uvicorn dimmeasure.api.main:app --port 8000 &
sleep 1 && curl http://localhost:8000/health
kill %1
docker --version
```

## 3. 验收清单

- [ ] `Dockerfile` 基于合适的 Python 基础镜像，安装 OpenCV 运行时依赖（`libgl1` 等），复制代码+安装 poetry 依赖，`CMD` 启动 uvicorn
- [ ] `docker-compose.yml` 定义服务 + 挂载 `data/`、`configs/` 为 volume（保证标定参数/数据库持久化，不随容器重建丢失）
- [ ] `docker compose up` 一键启动后，`curl http://localhost:8000/health` 和浏览器访问看板均正常
- [ ] 用一组新样品跑一次完整流程验证（上传图片 → 看板显示结果），确认容器内外行为一致
- [ ] README.md 补齐：项目简介、架构图（文字流程图：相机采集→API→测量算法→SQLite→看板）、`docker compose up` 一键启动说明、API 文档链接
- [ ] 录制 1 段 2-3 分钟演示视频（启动服务 → 上传样品图 → 看板展示结果）
- [ ] `docs/reports/`下整理齐全：重复性误差报告（Week20）+ 至少 1 份客户测试报告
- [ ] `docs/biz/quote_template.md` 固化报价单模板（POC样品测试 800-2000元 / 轻量化系统交付 3000-8000元，参考 TARGET.md §5）
- [ ] 已提交并推送，确认远程仓库 README 渲染正常

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 90min | P0 | Dockerfile + docker-compose.yml 编写与调试 |
| 工作日晚 ×1 | 60min | P0 | 容器内完整流程验证 |
| 工作日晚 ×1 | 75min | P0 | README + 架构图撰写 |
| 周末 ×1 | 60min | P0 | 演示视频录制 + 测试报告整理归档 |
| 周末 ×1 | 45min | P1 | 报价单模板 + 推送 |

时间不足时最低保留：Docker 一键启动跑通 + README 架构说明（演示视频和报价单模板可以精简但不要完全跳过，是对外交付的硬门槛）。

## 5. 本周学习要点

- OpenCV 在无 GUI 的容器环境里常见坑：缺少 `libgl1`/`libglib2.0-0` 等系统库会导致 `import cv2` 报错，Dockerfile 里需要显式 `apt-get install` 这些依赖（或使用 `opencv-python-headless` 替代 `opencv-python` 包，更适合服务端场景）。
- Volume 挂载是容器化应用「状态」管理的核心：标定参数、SQLite 数据库文件都应该在宿主机目录持久化，否则容器重启/重建数据全部丢失。
- 演示视频不需要专业剪辑，重点是让客户/面试官在几分钟内看懂「这个系统能干什么」：开场一句话说明用途，中间展示核心操作，结尾展示结果看板。
- 报价单模板提前固化好之后，后续每次接新 POC 只需要改样品信息和具体报价数字，大幅降低每次新客户沟通的准备成本。
- 资料：https://docs.docker.com/language/python/containerize/ 、https://pypi.org/project/opencv-python-headless/

## 6. 执行步骤

### Step 1 · Dockerfile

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

EXPOSE 8000
CMD ["uvicorn", "dimmeasure.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Step 2 · docker-compose.yml

```yaml
services:
  dim-measure:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./data:/app/data
      - ./configs:/app/configs
    restart: unless-stopped
```

```bash
docker compose build
docker compose up -d
curl http://localhost:8000/health
# 浏览器访问 http://localhost:8000/ 确认看板正常
docker compose logs -f   # 观察日志排查问题
```

### Step 3 · 完整流程容器内验证

```bash
curl -F "file=@data/samples/gaskets/sample1.jpg" "http://localhost:8000/measure?nominal_od=20.0&tolerance=0.5"
# 浏览器确认看板能看到这条新记录
docker compose down   # 测试完先关闭，确认 data/configs 挂载目录中的文件还在（验证持久化）
ls data/dimmeasure.db configs/calib_params.json
```

### Step 4 · README + 演示视频 + 报告归档

README.md 补充架构图区块（文字流程图即可）：

```markdown
## 架构

相机拍照/手动导入 → [FastAPI /measure] → 畸变校正 → 透视变换 → 阈值分割+轮廓提取
→ 像素当量换算 → 公差判定 → [SQLite 持久化] → [Web 看板展示]

## 一键启动

\`\`\`bash
docker compose up -d
# 浏览器打开 http://localhost:8000/ 查看看板
# API 文档: http://localhost:8000/docs
\`\`\`
```

录制 2-3 分钟演示视频；整理 `docs/reports/` 目录结构：

```
docs/reports/
├── repeatability_report.md      # Week20 重复性分析
└── customer_test_report_xxx.md  # Week20 客户测试报告
```

### Step 5 · 报价单模板

`docs/biz/quote_template.md`：

```markdown
# 服务报价单模板

## POC 样品测试（800-2000元）
- 内容：对贵司提供的样品（≤5件）做尺寸测量可行性验证，输出测试报告
- 周期：3-5 个工作日
- 交付物：测试报告（含重复性数据、误差分析）

## 轻量化成品质检系统交付（3000-8000元）
- 内容：定制化尺寸测量系统部署（含标定、测量算法适配、Web看板）
- 交付边界：仅限 2D 固定工位、固定光源方案
- 必须书面约定：漏检/误检指标、验收标准
- 交付物：Docker 部署包、使用文档、培训

> 定价参考 TARGET.md §5，第一年以跑通交付链路、拿到真实案例为目标，不追求利润最大化。
```

### Step 6 · 提交

```bash
git add -A
git commit -m "feat(week24): docker compose packaging + project1 delivery (README/demo/reports/quote template)"
git push
```
