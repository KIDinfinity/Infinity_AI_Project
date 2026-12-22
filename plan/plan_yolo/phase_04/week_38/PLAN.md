# Week 38 PLAN · 归档 + 追溯（Phase04 · 第10月 · 第2周）

## 0. 本周只做一件事

实现图片归档逻辑，把每次拍摄的图片按批次/工单规范命名存放，并建立「给定一张图片能反查所属批次/工单」的追溯能力。

不碰：异常处理/看门狗逻辑（Week39）。本周只做归档和追溯关联。

## 1. 资产锚点

- 项目3 的可追溯性核心（phase_04 week_38 README）。
- 本周之后多出来的东西：`src/linestation/archive.py` + 归档目录结构 + 追溯查询接口。

## 2. 起点（前置确认）

```bash
cd ~/lab/line-station
poetry run pytest -q
```

## 3. 验收清单

- [ ] `src/linestation/archive.py` 实现：给定批次号+工单序号+图片数据，按规范路径归档（如 `data/archive/<batch_no>/<item_seq>_<timestamp>.jpg`），并在 `WorkOrder` 表新增 `image_path` 字段记录归档路径
- [ ] 实现 `find_batch_by_image(image_path) -> Batch`：给定任意一张归档图片路径，能反查出所属批次和工单（可以从路径解析，也可以查数据库，两种方式都验证一下，说明各自优劣）
- [ ] 模拟归档 1 个批次（5个工单）的图片，验证归档后目录结构符合规范、文件都能找到
- [ ] 随机抽 1 张归档图片路径，调用追溯函数，验证能正确返回对应批次号/工单号/拍摄时间等信息
- [ ] `tests/test_archive.py` 覆盖归档路径生成规则 + 反查函数正确性
- [ ] `docs/notes/week38.md` 记录归档目录结构设计 + 为什么选择「路径命名+数据库记录」双重保障而不是只依赖一种方式
- [ ] 已提交并推送（`data/archive/*` 测试数据视情况 `.gitignore`）

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 75min | P0 | 归档路径生成 + 落盘逻辑 |
| 工作日晚 ×1 | 60min | P0 | WorkOrder 表增加 image_path 字段 + 关联写入 |
| 工作日晚 ×1 | 75min | P0 | 反查函数（路径解析版 + 数据库查询版） |
| 周末 ×1 | 60min | P0 | 模拟批次归档 + 追溯验证 |
| 周末 ×1 | 30min | P1 | 单测 + 笔记 + 推送 |

时间不足时最低保留：归档路径生成+落盘 + 数据库查询版反查函数（路径解析版可以简化或延后，只做一种可追溯方式也能满足核心需求）。

## 5. 本周学习要点

- 归档路径本身携带部分追溯信息（批次号在路径里）是一种"自解释"设计，即使数据库丢失也能靠文件系统结构大致还原归属，这是工业系统常见的"双重保险"思路：数据库查询更精确全面，路径命名作为兜底容灾手段。
- 文件归档和数据库记录必须保持事务一致性：理想情况是"先落盘成功，再写数据库记录"，如果写数据库失败，至少文件还在（不会丢失原始图像数据），后续可以靠文件扫描重建索引；如果顺序反过来，数据库记录了但文件落盘失败，会出现"有记录没图片"的脏数据。
- `item_seq` 工单序号和批次号组合构成了"全局唯一但仍可读"的追溯键，是设计追溯系统时区分"机器友好ID"（如数据库自增主键）和"人类友好ID"（如批次号+序号）两套体系的常见做法，二者都保留能应对不同查询场景。
- 资料：复用 Week37 已学 SQLAlchemy 知识，无新增外部资料。

## 6. 执行步骤

### Step 1 · 归档模块

`src/linestation/archive.py`：

```python
import argparse
import logging
from datetime import datetime
from pathlib import Path

from .logging_setup import setup_logging
from .models import Batch, SessionLocal, WorkOrder, init_db

log = logging.getLogger(__name__)

ARCHIVE_ROOT = Path("data/archive")


def archive_image(batch_no: str, item_seq: int, image_bytes: bytes) -> str:
    batch_dir = ARCHIVE_ROOT / batch_no
    batch_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename = f"{item_seq:03d}_{timestamp}.jpg"
    path = batch_dir / filename
    path.write_bytes(image_bytes)
    log.info("归档图片: %s", path)
    return str(path)


def find_batch_by_path(image_path: str) -> tuple[str, int]:
    """从路径解析批次号和工单序号（兜底方式，不依赖数据库）。"""
    p = Path(image_path)
    batch_no = p.parent.name
    item_seq = int(p.name.split("_")[0])
    return batch_no, item_seq


def find_batch_by_db(image_path: str) -> dict | None:
    """通过数据库精确查询（主要方式）。"""
    db = SessionLocal()
    try:
        order = db.query(WorkOrder).filter(WorkOrder.image_path == image_path).first()
        if not order:
            return None
        batch = db.query(Batch).filter(Batch.id == order.batch_id).first()
        return {"batch_no": batch.batch_no, "item_seq": order.item_seq, "status": order.status}
    finally:
        db.close()
```

在 `models.py` 的 `WorkOrder` 类增加字段：

```python
image_path = Column(String, nullable=True)
```

### Step 2 · 模拟批次归档

```bash
poetry run python -c "
from datetime import datetime
from linestation.models import Batch, WorkOrder, SessionLocal, init_db, generate_batch_no
from linestation.archive import archive_image

init_db()
db = SessionLocal()
batch = Batch(batch_no=generate_batch_no(datetime.utcnow(), 2), product_type='gasket')
db.add(batch); db.commit()

fake_image = b'fake-jpeg-bytes'
for i in range(1, 6):
    path = archive_image(batch.batch_no, i, fake_image)
    order = WorkOrder(batch_id=batch.id, item_seq=i, image_path=path)
    db.add(order)
db.commit()
print('归档完成，批次号:', batch.batch_no)
"
```

### Step 3 · 追溯验证

```bash
poetry run python -c "
from linestation.archive import find_batch_by_path, find_batch_by_db
import glob

sample_path = glob.glob('data/archive/*/001_*.jpg')[0]
print('路径解析方式:', find_batch_by_path(sample_path))
print('数据库查询方式:', find_batch_by_db(sample_path))
"
```

### Step 4 · 单测 + 提交

`tests/test_archive.py`：

```python
from linestation.archive import archive_image, find_batch_by_path


def test_archive_and_trace_back(tmp_path, monkeypatch):
    import linestation.archive as archive_mod
    monkeypatch.setattr(archive_mod, "ARCHIVE_ROOT", tmp_path)

    path = archive_image("BATCH_20261001_001", 3, b"fake")
    batch_no, item_seq = find_batch_by_path(path)
    assert batch_no == "BATCH_20261001_001"
    assert item_seq == 3
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week38): image archiving with batch/work-order traceability"
git push
```
