# Week 23 PLAN · Web 看板（Phase02 · 第6月 · 第3周）

## 0. 本周只做一件事

做一个简单的 Web 前端看板，展示测量历史记录（表格+筛选），能按时间/OK-NG 筛选查看，作为给客户演示的核心界面。

不碰：Docker 打包（Week24）。本周前端直接用 `uvicorn --reload` 本地跑，不做容器化。

## 1. 资产锚点

- 项目1 交付物之一，也是给客户演示的核心界面（phase_02 week_23 README）。
- 本周之后多出来的东西：`src/dimmeasure/api/templates/`（Jinja2模板）或独立前端静态页面，访问根路径 `/` 可看到可视化看板。

## 2. 起点（前置确认）

```bash
cd ~/lab/dim-measure
poetry add jinja2
poetry run pytest -q
curl "http://localhost:8000/measurements?limit=5"   # 确认 Week22 查询接口可用
```

## 3. 验收清单

- [ ] 技术选型（P0 推荐）：FastAPI + Jinja2 服务端渲染（不引入 React/Vue 构建链，保持轻量够用），`GET /` 返回一个 HTML 页面
- [ ] 看板展示：测量记录表格（时间、外径/内径测量值、OK/NG 状态高亮颜色区分、偏差量）
- [ ] 支持按 `is_ok`（全部/仅OK/仅NG）和日期范围筛选，筛选通过 URL query 参数实现（刷新页面即生效，不强制要求无刷新交互）
- [ ] 显示一个简单统计摘要：总测量次数、OK 占比、NG 占比
- [ ] 点击某条记录可以查看该次测量使用的原始图片（`<img>` 标签直接显示，图片通过一个静态文件服务接口暴露）
- [ ] `tests/test_dashboard.py` 覆盖 `GET /` 返回 200 且包含关键字段（如 "OK" 或 "NG" 字样）
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 60min | P0 | Jinja2 模板基础骨架 + 静态文件服务 |
| 工作日晚 ×1 | 90min | P0 | 看板主页面（表格+统计摘要） |
| 工作日晚 ×1 | 75min | P0 | 筛选功能（is_ok、日期范围） |
| 周末 ×1 | 60min | P0 | 图片展示 + 样式美化（够用即可，不追求美观） |
| 周末 ×1 | 30min | P1 | 单测 + 推送 |

时间不足时最低保留：表格展示全部记录 + OK/NG 颜色区分（筛选和图片展示可以简化，优先保证能看到数据）。

## 5. 本周学习要点

- Jinja2 服务端渲染对本项目规模（单机质检站原型、展示用途）是最省心的选择：不需要额外构建流程（webpack/vite），一个 `.html` 模板文件配合 FastAPI 的 `Jinja2Templates` 就能跑，前端 UI 美化本就是「够用即可」的优先级（TARGET.md 延期清单）。
- FastAPI 用 `app.mount("/static", StaticFiles(directory="data/captures"), name="static")` 可以直接把采集图片目录暴露成可访问的静态资源，前端用 `<img src="/static/xxx.jpg">` 引用。
- 筛选参数放在 URL query string（`/?is_ok=true&start=2026-06-01`）而不是纯前端状态，好处是可以直接分享/收藏某个筛选结果的链接，也不需要写 JS。
- 统计摘要（总数/OK占比/NG占比）用一次 SQL 聚合查询（`func.count`, `func.sum`）比把全部记录拉到内存里用 Python 算更高效，是数据量增长后的正确做法。
- 资料：https://fastapi.tiangolo.com/advanced/templates/ 、https://jinja.palletsprojects.com/en/stable/templates/

## 6. 执行步骤

### Step 1 · 模板骨架 + 静态文件服务

`src/dimmeasure/api/templates/dashboard.html`：

```html
<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>dim-measure 看板</title>
  <style>
    .ok { color: green; } .ng { color: red; font-weight: bold; }
    table { border-collapse: collapse; width: 100%; }
    td, th { border: 1px solid #ccc; padding: 6px 10px; }
  </style>
</head>
<body>
  <h1>尺寸测量看板</h1>
  <p>总次数: {{ total }} | OK占比: {{ ok_ratio }}% | NG占比: {{ ng_ratio }}%</p>
  <form method="get">
    <select name="is_ok">
      <option value="">全部</option>
      <option value="true">仅OK</option>
      <option value="false">仅NG</option>
    </select>
    <button type="submit">筛选</button>
  </form>
  <table>
    <tr><th>时间</th><th>外径(mm)</th><th>内径(mm)</th><th>状态</th><th>详情</th><th>图片</th></tr>
    {% for r in records %}
    <tr>
      <td>{{ r.created_at }}</td>
      <td>{{ r.outer_diameter_mm }}</td>
      <td>{{ r.inner_diameter_mm or '-' }}</td>
      <td class="{{ 'ok' if r.is_ok else 'ng' }}">{{ 'OK' if r.is_ok else 'NG' }}</td>
      <td>{{ r.detail }}</td>
      <td><img src="/static/{{ r.image_name }}" width="80"></td>
    </tr>
    {% endfor %}
  </table>
</body>
</html>
```

### Step 2 · 看板路由

在 `api/main.py` 补充：

```python
from pathlib import Path

from fastapi import Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

templates = Jinja2Templates(directory="src/dimmeasure/api/templates")
app.mount("/static", StaticFiles(directory="data/captures"), name="static")


@app.get("/")
def dashboard(request: Request, is_ok: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Measurement)
    if is_ok == "true":
        query = query.filter(Measurement.is_ok.is_(True))
    elif is_ok == "false":
        query = query.filter(Measurement.is_ok.is_(False))
    rows = query.order_by(Measurement.created_at.desc()).limit(50).all()

    total = db.query(Measurement).count()
    ok_count = db.query(Measurement).filter(Measurement.is_ok.is_(True)).count()
    ok_ratio = round(100 * ok_count / total, 1) if total else 0
    ng_ratio = round(100 - ok_ratio, 1) if total else 0

    records = [
        {
            "created_at": r.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            "outer_diameter_mm": round(r.outer_diameter_mm, 2),
            "inner_diameter_mm": round(r.inner_diameter_mm, 2) if r.inner_diameter_mm else None,
            "is_ok": r.is_ok, "detail": r.detail,
            "image_name": Path(r.sample_image_path).name,
        }
        for r in rows
    ]
    return templates.TemplateResponse(
        "dashboard.html",
        {"request": request, "records": records, "total": total, "ok_ratio": ok_ratio, "ng_ratio": ng_ratio},
    )
```

### Step 3 · 验证

```bash
poetry run uvicorn dimmeasure.api.main:app --reload --port 8000
# 浏览器访问 http://localhost:8000/ 和 http://localhost:8000/?is_ok=false
```

### Step 4 · 单测 + 提交

`tests/test_dashboard.py`：

```python
from fastapi.testclient import TestClient

from dimmeasure.api.main import app

client = TestClient(app)


def test_dashboard_returns_html():
    resp = client.get("/")
    assert resp.status_code == 200
    assert "text/html" in resp.headers["content-type"]
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week23): web dashboard with filtering and summary stats"
git push
```
