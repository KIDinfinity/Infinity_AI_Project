# Week 40 PLAN · 产线模拟整合（Phase04 · 第10月 · 第4周）

## 0. 本周只做一件事

把定时拍照、检测、OK/NG 标记、整批数据保存整合成一条模拟产线触发流程，完成第10月里程碑：产线时序、数据追溯模块开发完成。

不碰：项目1/2 能力的真正整合（Week41）。本周的"检测"环节先用占位/简化逻辑模拟，核心是验证「批次工单+归档+异常处理」三者能串起来跑。

## 1. 资产锚点

- 月10里程碑：产线时序、数据追溯模块开发完成（phase_04 week_40 README）。
- 本周之后多出来的东西：`src/linestation/simulator.py`（模拟产线主循环）+ 一次完整批次运行记录。

## 2. 起点（前置确认）

```bash
cd ~/lab/line-station
poetry run pytest -q
```

## 3. 验收清单

- [ ] `src/linestation/simulator.py` 实现模拟产线主循环：创建批次 → 按设定间隔（如每2秒）"拍照"（Week39 的 `fake_capture_camera` 或真实相机）→ 归档（Week38）→ 模拟检测判定 OK/NG（可先用随机或简单规则代替真实算法）→ 更新工单状态 → 异常处理兜底（Week39 看门狗）
- [ ] 跑一次完整批次模拟（如 10 个工单），全部流程走完不中断，即使中途故意触发 1-2 次模拟异常（超时/断线）也能继续处理后续工单
- [ ] 跑完后能查询该批次的统计摘要：总工单数、OK数、NG数、异常数，验证数字加总正确（总数=OK+NG+异常）
- [ ] 任选批次中 1 个工单，用 Week38 的追溯函数验证能查到对应归档图片和状态
- [ ] CLI `poetry run python -m linestation.simulator --batch-size 10 --interval 2` 跑通
- [ ] `tests/test_simulator.py` 覆盖：一次批次模拟后，数据库中批次/工单/异常记录数量符合预期
- [ ] `docs/notes/week40.md` 记录本周整合过程中遇到的衔接问题（如数据模型字段不匹配等）及解决方式
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 90min | P0 | 模拟产线主循环骨架（批次创建+循环拍照占位） |
| 工作日晚 ×1 | 75min | P0 | 接入归档 + 异常处理（复用 Week38-39） |
| 工作日晚 ×1 | 60min | P0 | 批次统计摘要查询 |
| 周末 ×1 | 60min | P0 | 完整批次模拟运行 + 追溯验证 |
| 周末 ×1 | 30min | P1 | 单测 + 笔记 + 推送 |

时间不足时最低保留：主循环跑通一次完整批次（即使只有 3-5 个工单）+ 统计摘要正确（追溯验证可以简化为手动查一次）。

## 5. 本周学习要点

- 本周是「整合周」而非「新功能周」：核心价值在于验证 Week37-39 做的三个独立模块（数据模型、归档追溯、异常处理）组合在一起能正确协作，这类整合工作往往会暴露模块间字段不匹配、调用顺序错误等问题，是提前在小范围（模拟阶段）发现比在正式集成（Week41-42）阶段才发现成本低得多。
- 模拟产线的"定时触发"本质上就是一个循环+ sleep 的简单实现，真实产线会用 PLC 信号或传感器触发（这些留到第二年），本阶段用时间间隔模拟已经足够验证系统逻辑的正确性。
- 统计摘要的"总数=OK+NG+异常"验证是一种简单但有效的数据完整性自检手段：如果加总对不上，说明流程中有工单被静默丢弃或重复计数，必须排查修复，这类自检逻辑值得在真实系统里长期保留。
- 资料：复用 Week37-39 已学内容，无新增外部资料。

## 6. 执行步骤

### Step 1 · 模拟产线主循环

`src/linestation/simulator.py`：

```python
import argparse
import logging
import random
import time
from datetime import datetime

from .archive import archive_image
from .exceptions import LineStationError
from .models import Batch, ExceptionLog, SessionLocal, WorkOrder, generate_batch_no, init_db
from .logging_setup import setup_logging
from .watchdog import with_timeout

log = logging.getLogger(__name__)


@with_timeout(seconds=3.0)
def simulate_capture(fail_probability: float = 0.1) -> bytes:
    if random.random() < fail_probability:
        from .exceptions import CameraDisconnectedError
        raise CameraDisconnectedError("模拟随机掉线")
    return b"fake-image-bytes"


def simulate_inspection() -> str:
    return "ok" if random.random() > 0.2 else "ng"


def run_batch(batch_size: int, interval: float, product_type: str = "gasket") -> str:
    db = SessionLocal()
    batch = Batch(batch_no=generate_batch_no(datetime.utcnow(), random.randint(1, 999)),
                  product_type=product_type)
    db.add(batch)
    db.commit()
    log.info("开始批次 %s，共 %d 个工单", batch.batch_no, batch_size)

    for seq in range(1, batch_size + 1):
        order = WorkOrder(batch_id=batch.id, item_seq=seq, status="pending")
        db.add(order)
        db.commit()
        try:
            image_bytes = simulate_capture()
            path = archive_image(batch.batch_no, seq, image_bytes)
            order.image_path = path
            order.status = simulate_inspection()
        except LineStationError as exc:
            order.status = "exception"
            db.add(ExceptionLog(exception_type=type(exc).__name__, message=str(exc), work_order_id=order.id))
            log.warning("工单 %d 异常: %s", seq, exc)
        db.commit()
        time.sleep(interval)

    db.close()
    log.info("批次 %s 完成", batch.batch_no)
    return batch.batch_no


def summarize(batch_no: str) -> dict:
    db = SessionLocal()
    batch = db.query(Batch).filter(Batch.batch_no == batch_no).first()
    orders = db.query(WorkOrder).filter(WorkOrder.batch_id == batch.id).all()
    summary = {
        "total": len(orders),
        "ok": sum(1 for o in orders if o.status == "ok"),
        "ng": sum(1 for o in orders if o.status == "ng"),
        "exception": sum(1 for o in orders if o.status == "exception"),
    }
    db.close()
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch-size", type=int, default=10)
    parser.add_argument("--interval", type=float, default=2.0)
    args = parser.parse_args()
    setup_logging()
    init_db()

    batch_no = run_batch(args.batch_size, args.interval)
    summary = summarize(batch_no)
    log.info("批次摘要: %s", summary)
    assert summary["total"] == summary["ok"] + summary["ng"] + summary["exception"], "统计数字对不上！"


if __name__ == "__main__":
    main()
```

### Step 2 · 运行验证

```bash
poetry run python -m linestation.simulator --batch-size 10 --interval 1
```

### Step 3 · 单测 + 提交

`tests/test_simulator.py`：

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from linestation.models import Base
import linestation.simulator as sim_mod


def test_run_batch_produces_matching_counts(tmp_path, monkeypatch):
    engine = create_engine(f"sqlite:///{tmp_path}/test.db")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    monkeypatch.setattr(sim_mod, "SessionLocal", Session)
    monkeypatch.setattr("linestation.models.SessionLocal", Session)
    monkeypatch.setattr("linestation.archive.ARCHIVE_ROOT", tmp_path / "archive")

    batch_no = sim_mod.run_batch(batch_size=5, interval=0)
    summary = sim_mod.summarize(batch_no)
    assert summary["total"] == 5
    assert summary["total"] == summary["ok"] + summary["ng"] + summary["exception"]
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week40): simulated line pipeline integrating batch/archive/exception handling"
git push
```
