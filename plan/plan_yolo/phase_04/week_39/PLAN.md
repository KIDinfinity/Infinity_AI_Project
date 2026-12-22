# Week 39 PLAN · 异常处理（Phase04 · 第10月 · 第3周）

## 0. 本周只做一件事

实现超时处理、异常捕获、看门狗逻辑，模拟「相机掉线/超时无响应」等异常场景，验证系统能正确捕获并记录而不是崩溃。

不碰：完整产线模拟整合（Week40）。本周只验证各个异常处理单元本身。

## 1. 资产锚点

- 项目3 的稳定性保障模块（phase_04 week_39 README）。
- 本周之后多出来的东西：`src/linestation/watchdog.py` + `src/linestation/exceptions.py` + 异常场景模拟测试。

## 2. 起点（前置确认）

```bash
cd ~/lab/line-station
poetry run pytest -q
```

## 3. 验收清单

- [ ] `src/linestation/exceptions.py` 定义业务异常类型（`CameraTimeoutError`、`CameraDisconnectedError`、`InspectionError`），而不是让底层异常（如普通 `Exception`）直接冒泡
- [ ] `src/linestation/watchdog.py` 实现一个超时装饰器/上下文管理器，包裹「拍照」这类可能耗时过长的操作，超过设定时间自动抛出 `CameraTimeoutError` 而不是无限等待
- [ ] 模拟相机"掉线"场景（用一个会 sleep 很久或抛异常的假函数代替真实拍照调用），验证看门狗逻辑能在设定超时时间内正确中断并记录日志，不会让整个程序卡死
- [ ] 所有异常都要被捕获并记录到日志 + 写入数据库（新增 `ExceptionLog` 表：时间、异常类型、异常信息、关联工单号），而不是让程序直接崩溃退出
- [ ] 连续模拟 3 种异常场景（超时、掉线、检测算法本身报错）各跑一次，确认三种都能被正确分类记录，互不影响后续正常工单处理
- [ ] `tests/test_watchdog.py` 覆盖超时装饰器：给定一个故意 sleep 超过阈值的函数，验证正确抛出超时异常
- [ ] `docs/notes/week39.md` 记录看门狗超时阈值怎么定的（参考单次拍照+检测正常耗时的合理倍数）
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 60min | P0 | 业务异常类型定义 |
| 工作日晚 ×1 | 90min | P0 | 超时装饰器/看门狗逻辑实现 |
| 工作日晚 ×1 | 75min | P0 | ExceptionLog 表 + 异常记录落库 |
| 周末 ×1 | 60min | P0 | 模拟 3 种异常场景验证 |
| 周末 ×1 | 30min | P1 | 单测 + 笔记 + 推送 |

时间不足时最低保留：超时装饰器 + 至少 1 种异常场景的捕获记录验证（Modbus TCP 仅需知道概念，本周完全不涉及实操）。

## 5. 本周学习要点

- 自定义业务异常类型（继承自 `Exception`）比到处捕获裸 `Exception` 更利于精确处理：调用方可以针对性地 `except CameraTimeoutError` 做重试，`except InspectionError` 做跳过记录，而不需要用字符串匹配异常信息这种脆弱方式区分异常类型。
- Python 实现超时控制常见方式：`signal.alarm`（仅 Unix，且和多线程有冲突）、`concurrent.futures.ThreadPoolExecutor` + `future.result(timeout=...)`（跨平台更通用，推荐用这种），或 `asyncio.wait_for`（异步场景）。本项目用线程池方式更简单可控。
- 看门狗（watchdog）模式的核心价值：任何单次操作异常都不应该拖垮整个系统的持续运行能力，必须有「检测到异常 → 记录 → 跳过/重试 → 继续处理下一个工单」的恢复机制，这是从"能跑的脚本"到"能稳定运行的系统"的关键差异。
- 超时阈值设定不是越短越好：太短会把正常的（略慢的）操作误判为超时，太长起不到及时发现异常的作用；经验做法是测量正常操作耗时的分布，取 P99 耗时的 2-3 倍作为超时阈值起点，再根据实际运行情况调整。
- 资料：https://docs.python.org/3/library/concurrent.futures.html

## 6. 执行步骤

### Step 1 · 异常类型定义

`src/linestation/exceptions.py`：

```python
class LineStationError(Exception):
    """所有产线相关异常的基类"""


class CameraTimeoutError(LineStationError):
    """相机拍照超时"""


class CameraDisconnectedError(LineStationError):
    """相机连接断开"""


class InspectionError(LineStationError):
    """检测算法执行出错"""
```

### Step 2 · 看门狗超时装饰器

`src/linestation/watchdog.py`：

```python
import functools
import logging
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeoutError

from .exceptions import CameraTimeoutError

log = logging.getLogger(__name__)


def with_timeout(seconds: float):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            with ThreadPoolExecutor(max_workers=1) as executor:
                future = executor.submit(func, *args, **kwargs)
                try:
                    return future.result(timeout=seconds)
                except FutureTimeoutError as exc:
                    log.error("操作 %s 超时(>%ss)", func.__name__, seconds)
                    raise CameraTimeoutError(f"{func.__name__} 超时") from exc
        return wrapper
    return decorator
```

### Step 3 · 异常记录表 + 批量处理包装

在 `models.py` 新增：

```python
class ExceptionLog(Base):
    __tablename__ = "exception_logs"

    id = Column(Integer, primary_key=True)
    occurred_at = Column(DateTime, default=datetime.utcnow)
    exception_type = Column(String)
    message = Column(String)
    work_order_id = Column(Integer, ForeignKey("work_orders.id"), nullable=True)
```

处理单个工单的包装逻辑（示例）：

```python
import time

from .exceptions import LineStationError
from .models import ExceptionLog, SessionLocal
from .watchdog import with_timeout


@with_timeout(seconds=3.0)
def fake_capture_camera(fail_mode: str | None = None):
    if fail_mode == "timeout":
        time.sleep(10)
    if fail_mode == "disconnected":
        from .exceptions import CameraDisconnectedError
        raise CameraDisconnectedError("模拟相机断线")
    return b"fake-image-bytes"


def process_work_order(work_order_id: int, fail_mode: str | None = None) -> bool:
    db = SessionLocal()
    try:
        fake_capture_camera(fail_mode)
        return True
    except LineStationError as exc:
        db.add(ExceptionLog(
            exception_type=type(exc).__name__, message=str(exc), work_order_id=work_order_id,
        ))
        db.commit()
        return False
    finally:
        db.close()
```

### Step 4 · 模拟 3 种异常场景

```bash
poetry run python -c "
from linestation.models import init_db
from linestation.workflow import process_work_order  # 按实际放置位置调整

init_db()
print('正常:', process_work_order(1, None))
print('超时:', process_work_order(2, 'timeout'))
print('断线:', process_work_order(3, 'disconnected'))
"
```

### Step 5 · 单测 + 提交

`tests/test_watchdog.py`：

```python
import time

import pytest

from linestation.exceptions import CameraTimeoutError
from linestation.watchdog import with_timeout


def test_timeout_raises_camera_timeout_error():
    @with_timeout(seconds=0.5)
    def slow_func():
        time.sleep(2)

    with pytest.raises(CameraTimeoutError):
        slow_func()
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week39): timeout watchdog + custom exceptions + exception logging"
git push
```
