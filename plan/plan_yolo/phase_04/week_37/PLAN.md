# Week 37 PLAN · 批次工单模型（Phase04 · 第10月 · 第1周）

## 0. 本周只做一件事

设计批次号/工单数据模型，能表达「一个批次包含多个工件、每个工件对应一次检测记录」的关系，为后续可追溯性打基础。

不碰：图片归档关联逻辑的完整实现（Week38）。本周先把数据模型设计清楚并建表，不急于接入真实采集流程。

## 1. 资产锚点

- 项目3【模拟产线视觉检测工作站】的数据骨架起点（phase_04 week_37 README）。
- 本周之后多出来的东西：`~/lab/line-station` 新仓库 + `src/linestation/models.py`（批次/工单数据模型）。

## 2. 起点（前置确认）

```bash
cd ~/lab
ls dim-measure defect-detect   # 项目1/2 作为复用参考
```

## 3. 验收清单

- [ ] `~/lab/line-station` 新仓库，复用脚手架结构（日志/配置/pytest/FastAPI/SQLAlchemy，可直接参考 dim-measure 的 db.py 模式）
- [ ] `src/linestation/models.py` 定义 `Batch`（批次：id、batch_no、created_at、product_type、operator）和 `WorkOrder`（工单：id、batch_id外键、item_seq、status）两张表，一对多关系
- [ ] 能通过代码创建 1 个批次 + 该批次下 5 个工单记录，并反查「某批次下所有工单」
- [ ] `batch_no` 命名规范确定并写入文档（如 `BATCH_<yyyyMMdd>_<序号>`），保证同一天多批次不冲突
- [ ] `tests/test_models.py` 覆盖批次-工单一对多关系的创建和查询
- [ ] `docs/notes/week37.md` 记录数据模型 ER 关系图（文字版即可）+ 字段设计理由
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 60min | P0 | 新仓库骨架搭建 |
| 工作日晚 ×1 | 90min | P0 | Batch/WorkOrder 模型设计 + 建表 |
| 工作日晚 ×1 | 60min | P0 | 批次号命名规范 + 创建/查询验证 |
| 周末 ×1 | 45min | P1 | 单测 + 笔记 + 推送 |

时间不足时最低保留：两张表建好 + 能创建/查询一对多关系（命名规范可以先定个简单版本，后续迭代）。

## 5. 本周学习要点

- 批次（Batch）和工单（WorkOrder）是一对多关系的经典建模场景：一个批次对应一次生产/检测任务的集合，工单是其中每个具体工件的追踪单元；这种分层结构是产线追溯系统的标准设计模式，为后续「按批次统计合格率」「按工单查单个工件历史」打基础。
- SQLAlchemy 的一对多关系用 `relationship()` + `ForeignKey` 声明，查询时用 `batch.work_orders`（如果配置了 `relationship`）或显式 `db.query(WorkOrder).filter(WorkOrder.batch_id == batch.id)`，后者更直观适合刚接触 ORM 关系的阶段。
- 批次号命名要考虑「人类可读+避免冲突」两个目标：日期+序号的组合（如 `BATCH_20261001_001`）既方便人工识别又天然按时间排序，是工业场景常见做法。
- 资料：https://docs.sqlalchemy.org/en/20/orm/relationships.html

## 6. 执行步骤

### Step 1 · 新仓库骨架

```bash
cd ~/lab
mkdir line-station && cd line-station
git init
cp ../dim-measure/pyproject.toml .
poetry install
mkdir -p src/linestation/api configs logs data docs/notes tests
touch src/linestation/__init__.py src/linestation/api/__init__.py
cp ../dim-measure/src/dimmeasure/logging_setup.py src/linestation/logging_setup.py
sed -i '' 's/dimmeasure/linestation/g' src/linestation/*.py 2>/dev/null || true
```

### Step 2 · 数据模型

`src/linestation/models.py`：

```python
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, create_engine
from sqlalchemy.orm import DeclarativeBase, relationship, sessionmaker

DB_PATH = "data/linestation.db"
engine = create_engine(f"sqlite:///{DB_PATH}")
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


class Batch(Base):
    __tablename__ = "batches"

    id = Column(Integer, primary_key=True)
    batch_no = Column(String, unique=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    product_type = Column(String)
    operator = Column(String)

    work_orders = relationship("WorkOrder", back_populates="batch")


class WorkOrder(Base):
    __tablename__ = "work_orders"

    id = Column(Integer, primary_key=True)
    batch_id = Column(Integer, ForeignKey("batches.id"))
    item_seq = Column(Integer)
    status = Column(String, default="pending")  # pending/inspected/ok/ng

    batch = relationship("Batch", back_populates="work_orders")


def init_db() -> None:
    Base.metadata.create_all(engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def generate_batch_no(date: datetime, seq: int) -> str:
    return f"BATCH_{date:%Y%m%d}_{seq:03d}"
```

### Step 3 · 验证创建+查询

```bash
poetry run python -c "
from datetime import datetime
from linestation.models import Batch, WorkOrder, SessionLocal, init_db, generate_batch_no

init_db()
db = SessionLocal()
batch = Batch(batch_no=generate_batch_no(datetime.utcnow(), 1), product_type='gasket', operator='me')
db.add(batch)
db.commit()

for i in range(1, 6):
    db.add(WorkOrder(batch_id=batch.id, item_seq=i))
db.commit()

orders = db.query(WorkOrder).filter(WorkOrder.batch_id == batch.id).all()
print(f'批次 {batch.batch_no} 下共 {len(orders)} 个工单')
"
```

### Step 4 · 单测 + 提交

`tests/test_models.py`：

```python
from datetime import datetime

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from linestation.models import Base, Batch, WorkOrder, generate_batch_no


def test_batch_workorder_one_to_many():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    db = Session()

    batch = Batch(batch_no=generate_batch_no(datetime(2026, 10, 1), 1), product_type="gasket")
    db.add(batch)
    db.commit()
    for i in range(1, 4):
        db.add(WorkOrder(batch_id=batch.id, item_seq=i))
    db.commit()

    orders = db.query(WorkOrder).filter(WorkOrder.batch_id == batch.id).all()
    assert len(orders) == 3
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week37): batch/work-order data model for line traceability"
git remote add origin <your-repo-url>
git push -u origin main
```
