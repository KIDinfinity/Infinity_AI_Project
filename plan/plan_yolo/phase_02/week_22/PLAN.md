# Week 22 PLAN · 数据存储（Phase02 · 第6月 · 第2周）

## 0. 本周只做一件事

设计 SQLite 数据模型，把每次测量的图片和结果持久化，`/measure` 接口调用后自动落库，提供按时间/样品查询测量记录的能力。

不碰：Web 前端看板（Week23）。本周只做数据层，查询先用接口/脚本验证，不做可视化界面。

## 1. 资产锚点

- 支撑 Week23 Web 看板的数据来源（phase_02 week_22 README）。
- 本周之后多出来的东西：`src/dimmeasure/db.py`（SQLAlchemy模型+会话）+ `/measure` 接口写库 + `/measurements` 查询接口。

## 2. 起点（前置确认）

```bash
cd ~/lab/dim-measure
poetry add sqlalchemy
poetry run pytest -q
poetry run uvicorn dimmeasure.api.main:app --reload --port 8000 &
sleep 1 && curl http://localhost:8000/health
```

## 3. 验收清单

- [ ] `src/dimmeasure/db.py` 定义 `Measurement` 表（字段：id、created_at、sample_image_path、nominal_od_mm、tolerance_mm、outer_diameter_mm、inner_diameter_mm、is_ok、detail）
- [ ] `/measure` 接口调用成功后把结果 + 上传的原图（存到 `data/captures/` 并记录路径）写入 SQLite（`data/dimmeasure.db`）
- [ ] 新增 `GET /measurements` 接口，支持按时间范围/`is_ok` 筛选，返回列表（分页，默认返回最近 20 条）
- [ ] 连续调用 `/measure` 5 次（不同样品），确认 `/measurements` 能查到全部 5 条记录且字段完整
- [ ] 数据库连接使用 FastAPI 依赖注入（`Depends`）管理会话生命周期，而不是全局单例裸用
- [ ] `tests/test_db.py` 覆盖：写入一条记录后能查询出来，字段值正确
- [ ] `docs/notes/week22.md` 记录表结构设计理由（为何保留 `sample_image_path` 而非直接存二进制图片数据）
- [ ] 已提交并推送（`data/dimmeasure.db`、`data/captures/*` 需在 `.gitignore` 中忽略）

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 75min | P0 | SQLAlchemy 模型 + 建表 |
| 工作日晚 ×1 | 75min | P0 | /measure 接口接入写库逻辑 |
| 工作日晚 ×1 | 60min | P0 | /measurements 查询接口（筛选+分页） |
| 周末 ×1 | 45min | P0 | 多次调用验证数据完整性 |
| 周末 ×1 | 45min | P1 | 单测 + 笔记 + 推送 |

时间不足时最低保留：建表 + /measure 写库 + 最简单的 /measurements 查询（不做筛选分页，先能查全部记录）。

## 5. 本周学习要点

- 图片数据通常不直接存进关系型数据库（会让数据库体积暴涨、备份困难），标准做法是存文件系统路径（或对象存储路径），数据库只存元数据和路径引用。
- SQLAlchemy 的 `Session` 生命周期管理：FastAPI 里用 `Depends(get_db)` 模式，每个请求创建一个会话，请求结束后关闭，避免连接泄漏或跨请求数据污染。
- SQLite 在单机原型阶段够用，支持并发读但写入时有锁争用；本项目场景（单机本地质检站）完全够用，不需要 PostgreSQL 等重型方案——符合「够用即可，不过度工程化」原则。
- 分页查询用 `offset`/`limit` 最简单直接；本项目数据量级（单机质检）不需要游标分页等复杂优化。
- 资料：https://docs.sqlalchemy.org/en/20/orm/quickstart.html 、https://fastapi.tiangolo.com/tutorial/sql-databases/

## 6. 执行步骤

### Step 1 · 数据模型

`src/dimmeasure/db.py`：

```python
from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

DB_PATH = "data/dimmeasure.db"
engine = create_engine(f"sqlite:///{DB_PATH}")
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


class Measurement(Base):
    __tablename__ = "measurements"

    id = Column(Integer, primary_key=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    sample_image_path = Column(String)
    nominal_od_mm = Column(Float)
    tolerance_mm = Column(Float)
    outer_diameter_mm = Column(Float)
    inner_diameter_mm = Column(Float, nullable=True)
    is_ok = Column(Boolean)
    detail = Column(String)


def init_db() -> None:
    Base.metadata.create_all(engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

### Step 2 · 接入 /measure 写库 + /measurements 查询

在 `api/main.py` 补充：

```python
from datetime import datetime
from pathlib import Path

from fastapi import Depends
from sqlalchemy.orm import Session

from ..db import Measurement, get_db, init_db

init_db()


@app.post("/measure")
async def measure_endpoint(
    file: UploadFile = File(...),
    nominal_od: float = Query(...),
    tolerance: float = Query(...),
    db: Session = Depends(get_db),
) -> dict:
    # ...(沿用 Week21 的解析+测量逻辑)...
    save_path = Path("data/captures") / f"{datetime.utcnow():%Y%m%d_%H%M%S}_{file.filename}"
    save_path.parent.mkdir(parents=True, exist_ok=True)
    save_path.write_bytes(data)

    record = Measurement(
        sample_image_path=str(save_path),
        nominal_od_mm=nominal_od,
        tolerance_mm=tolerance,
        outer_diameter_mm=result["outer_diameter_mm"],
        inner_diameter_mm=result["inner_diameter_mm"],
        is_ok=ok,
        detail=detail,
    )
    db.add(record)
    db.commit()

    return {"id": record.id, **response_body}


@app.get("/measurements")
def list_measurements(
    is_ok: bool | None = None,
    limit: int = 20,
    offset: int = 0,
    db: Session = Depends(get_db),
) -> list[dict]:
    query = db.query(Measurement)
    if is_ok is not None:
        query = query.filter(Measurement.is_ok == is_ok)
    rows = query.order_by(Measurement.created_at.desc()).offset(offset).limit(limit).all()
    return [
        {
            "id": r.id, "created_at": r.created_at.isoformat(),
            "outer_diameter_mm": r.outer_diameter_mm, "is_ok": r.is_ok, "detail": r.detail,
        }
        for r in rows
    ]
```

### Step 3 · 验证

```bash
poetry run uvicorn dimmeasure.api.main:app --reload --port 8000 &
for f in data/samples/gaskets/*.jpg; do
  curl -s -F "file=@$f" "http://localhost:8000/measure?nominal_od=20.0&tolerance=0.5"
done
curl "http://localhost:8000/measurements?limit=10" | python3 -m json.tool
```

### Step 4 · 单测 + 提交

`tests/test_db.py`：

```python
from dimmeasure.db import Base, Measurement
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


def test_write_and_query_measurement():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    db = Session()

    record = Measurement(sample_image_path="x.jpg", nominal_od_mm=20.0, tolerance_mm=0.5,
                          outer_diameter_mm=20.1, inner_diameter_mm=None, is_ok=True, detail="ok")
    db.add(record)
    db.commit()

    fetched = db.query(Measurement).first()
    assert fetched.outer_diameter_mm == 20.1
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week22): SQLite persistence for measurement records + query endpoint"
git push
```
