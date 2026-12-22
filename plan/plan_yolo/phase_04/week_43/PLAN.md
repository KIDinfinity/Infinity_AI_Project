# Week 43 PLAN · 边界测试（Phase04 · 第11月 · 第3周）

## 0. 本周只做一件事

做边界 case 测试（过曝/失焦/无工件）+ 历史数据回放测试，模拟 NG 剔除信号输出，验证系统在异常输入下不崩溃且有合理处理逻辑。

不碰：项目3 最终交付和 POC（Week44）。本周只做质量保障测试，不整理交付文档。

## 1. 资产锚点

- 项目3 交付前的质量保障环节（phase_04 week_43 README）。
- 本周之后多出来的东西：`tests/test_edge_cases.py`（边界case测试集）+ `src/linestation/replay.py`（历史回放工具）+ 模拟NG信号输出逻辑。

## 2. 起点（前置确认）

```bash
cd ~/lab/line-station
docker compose up -d   # Week42 的整套服务
poetry run pytest -q
```

## 3. 验收清单

- [ ] 准备 3 类边界测试图片：过曝（大面积死白，可用手机闪光灯怼着拍或后期调亮）、失焦（故意手动失焦拍摄模糊图）、无工件（空背景照片），每类 ≥2 张
- [ ] 对这些边界图分别跑 `inspection_modes.inspect`（测量模式和缺陷模式各跑一次），验证：不会抛出未处理异常导致程序崩溃；返回结果中明确标注"无法判定"或类似状态（而不是给出一个误导性的虚假 OK/NG 结果）
- [ ] 若当前实现在边界 case 下直接抛异常，本周需要补充针对性的异常捕获+降级处理（如"未检测到轮廓"时返回 `is_ok=None, detail="无法识别工件，建议人工复检"` 而不是让程序崩溃或误判OK）
- [ ] `src/linestation/replay.py` 实现：从历史归档的图片目录批量重新跑一遍检测流程（不触发新的模拟拍照），验证检测逻辑在真实历史数据上保持稳定（重复跑同一批历史图片，结果应完全一致，验证系统无随机性副作用导致的不稳定）
- [ ] 模拟 NG 剔除信号输出：工单判定为 NG 时，除了记录状态，额外输出一个"模拟信号"（如打印/写入一个状态文件 `data/signals/ng_signal_<batch_no>_<seq>.flag`），为真实产线对接 PLC 信号预留接口形态
- [ ] `tests/test_edge_cases.py` 覆盖以上边界 case，确认均有对应处理逻辑、程序不崩溃
- [ ] `docs/notes/week43.md` 记录测试发现的问题和修复方式
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 60min | P0 | 准备边界测试图片 |
| 工作日晚 ×1 | 90min | P0 | 边界case测试 + 发现问题后补充降级处理逻辑 |
| 工作日晚 ×1 | 75min | P0 | 历史数据回放工具实现 |
| 周末 ×1 | 60min | P0 | 模拟NG信号输出 + 回放测试验证 |
| 周末 ×1 | 30min | P1 | 单测 + 笔记 + 推送 |

时间不足时最低保留：至少验证 2 类边界case不崩溃（过曝/无工件优先，失焦可延后）+ NG信号输出的最简单实现（写文件即可）。

## 5. 本周学习要点

- 边界测试的核心价值观：一个"能在理想输入下正确工作"的系统和一个"工业级可用"的系统之间的差距，往往就体现在对异常/边界输入的处理上；提前主动构造这些场景测试，比等真实用户在产线上遇到才暴露问题成本低得多。
- 对无法判定的情况，返回"不确定/建议人工复核"状态比强行给出一个可能错误的 OK/NG 判定更负责任——这是工业质检系统设计的重要原则：宁可降级为人工介入，也不能让算法在信心不足时给出误导性结论。
- 回放测试（replay）是验证系统"确定性/可重复性"的标准手段：同样的输入应该得到同样的输出，如果算法里有未受控的随机性（比如之前模拟检测用了 `random.random()`），在真实算法替换后这个问题会自然消失，但验证这件事本身的习惯值得保留。
- 真实产线对接 PLC/继电器信号涉及 Modbus TCP 等协议（TARGET.md 明确标注"实操放第二年"，本阶段只需要了解概念），本周用"写信号文件"模拟信号输出的时序和触发逻辑，为以后真正对接硬件时预留清晰的接口形态。
- 资料：复用已学内容，无新增外部资料。

## 6. 执行步骤

### Step 1 · 准备边界测试图片

```bash
mkdir -p data/edge_cases/{overexposed,blurry,no_item}
# 过曝：用手机闪光灯怼拍反光零件，或用图像编辑工具把正常图整体调亮
# 失焦：拍摄时故意手动对焦错位
# 无工件：清空拍摄台面直接拍背景
```

### Step 2 · 边界case测试 + 降级处理

先跑一遍观察当前行为：

```bash
poetry run python -c "
from linestation.inspection_modes import inspect
from pathlib import Path

for f in Path('data/edge_cases/no_item').glob('*.jpg'):
    try:
        result = inspect(f.read_bytes(), mode='measure')
        print(f, result)
    except Exception as e:
        print(f, '抛出异常:', e)
"
```

若观察到直接抛异常崩溃，在 `inspection_modes.py` 补充降级处理：

```python
def inspect(image_bytes: bytes, mode: str, **kwargs) -> dict:
    try:
        # ...原有逻辑...
        pass
    except ValueError as exc:
        return {"mode": mode, "is_ok": None, "detail": f"无法判定: {exc}，建议人工复检"}
```

### Step 3 · 历史回放工具

`src/linestation/replay.py`：

```python
import argparse
import glob
import logging

from .inspection_modes import inspect
from .logging_setup import setup_logging

log = logging.getLogger(__name__)


def replay(archive_dir: str, mode: str) -> list[dict]:
    results = []
    for path in sorted(glob.glob(f"{archive_dir}/**/*.jpg", recursive=True)):
        with open(path, "rb") as f:
            result = inspect(f.read(), mode=mode)
        results.append({"path": path, **result})
    return results


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive-dir", default="data/archive")
    parser.add_argument("--mode", default="measure")
    args = parser.parse_args()
    setup_logging()

    results = replay(args.archive_dir, args.mode)
    for r in results:
        log.info("%s -> is_ok=%s detail=%s", r["path"], r["is_ok"], r["detail"])


if __name__ == "__main__":
    main()
```

```bash
poetry run python -m linestation.replay --archive-dir data/archive --mode measure
# 再跑一次，对比两次输出结果是否完全一致
poetry run python -m linestation.replay --archive-dir data/archive --mode measure
```

### Step 4 · NG 信号输出

在 `simulator.py` 的工单处理逻辑里，判定为 NG 时追加：

```python
from pathlib import Path

def emit_ng_signal(batch_no: str, item_seq: int) -> None:
    signal_dir = Path("data/signals")
    signal_dir.mkdir(parents=True, exist_ok=True)
    (signal_dir / f"ng_signal_{batch_no}_{item_seq:03d}.flag").touch()
```

### Step 5 · 单测 + 提交

`tests/test_edge_cases.py`：

```python
from linestation.inspection_modes import inspect


def test_no_item_image_returns_uncertain_not_crash():
    blank_image_bytes = b"..."  # 用真实的空白测试图字节数据替换
    result = inspect(blank_image_bytes, mode="measure")
    assert result["is_ok"] in (None, False)  # 不应该是误判的 True
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week43): edge case handling + replay testing + NG signal emission"
git push
```
