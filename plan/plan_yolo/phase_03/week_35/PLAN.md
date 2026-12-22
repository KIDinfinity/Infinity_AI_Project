# Week 35 PLAN · 性能评估（Phase03 · 第9月 · 第3周）

## 0. 本周只做一件事

测试 OpenVINO 推理的延迟/吞吐量，对比 CPU 不同线程配置的差异，可选尝试 INT8 量化，产出一份性能报告。

不碰：项目2 最终交付整合（Week36）。本周只专注性能数字本身。

## 1. 资产锚点

- 项目2 交付物之一（性能报告）（phase_03 week_35 README）。
- 本周之后多出来的东西：`src/defectdetect/benchmark.py` + `docs/reports/inference_performance_report.md`。

## 2. 起点（前置确认）

```bash
cd ~/lab/defect-detect
poetry run pytest -q
poetry run python -m defectdetect.openvino_infer --image data/test_holdout/t1.jpg   # 确认 Week34 推理可用
```

## 3. 验收清单

- [ ] `src/defectdetect/benchmark.py` 对同一张图连续推理 ≥50 次（跳过前几次"热身"推理，避免首次调用的额外开销影响统计），统计平均延迟、P95延迟、吞吐量（张/秒）
- [ ] 对比默认 CPU 配置 vs 显式设置推理线程数（`ov.properties.inference_num_threads`）对延迟的影响，记录差异
- [ ] 如果本地有集成显卡/独立显卡支持 OpenVINO GPU 插件，可选尝试 `compiled_model = core.compile_model(model, "GPU")` 对比 CPU/GPU 延迟差异；没有条件则在报告中明确注明「本机无GPU，仅测试CPU」
- [ ] 可选（P1）：用 OpenVINO 的 NNCF 或 POT 工具对模型做 INT8 量化，对比量化前后推理延迟和精度（用 Week31 的 ground truth 测试集验证量化后漏检/误检是否明显变差）
- [ ] 结合 Week32 的传统视觉耗时数据，三方对比（传统视觉 / PyTorch / OpenVINO）整理进报告
- [ ] `tests/test_benchmark.py` 覆盖统计函数（给定一组耗时数据，正确计算均值/P95）
- [ ] `docs/reports/inference_performance_report.md` 产出完整报告
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 75min | P0 | benchmark.py 延迟/吞吐量统计实现 |
| 工作日晚 ×1 | 60min | P0 | 线程数配置对比测试 |
| 工作日晚 ×1 | 60min | P1 | （可选）INT8 量化尝试 |
| 周末 ×1 | 75min | P0 | 三方案性能对比整理 + 报告撰写 |
| 周末 ×1 | 30min | P1 | 单测 + 推送 |

时间不足时最低保留：基础延迟/吞吐量统计 + 三方案对比报告（线程数配置和INT8量化都是P1，可延后或跳过并在报告中说明）。

## 5. 本周学习要点

- 性能测试要区分「冷启动」和「稳定态」：第一次推理通常因为内存分配、缓存未命中等原因明显慢于后续调用，正式统计前应该先跑几次"热身"推理丢弃结果，再统计后续稳定态的延迟。
- P95 延迟（95% 的请求耗时都低于这个值）比平均延迟更能反映真实使用体验中的"最差情况"，工业场景对稳定的响应时间通常比平均值更关心（避免偶尔的超时拖慢产线节拍）。
- `inference_num_threads` 控制 OpenVINO CPU 推理使用的线程数，默认通常是物理核心数；线程数不是越多越好，过多线程可能因为调度开销反而变慢，需要实测找到最优值。
- INT8 量化把模型权重/激活从 FP32 压缩到 INT8，能显著提升推理速度（通常 2-4倍）并减小模型体积，但会有一定精度损失；量化是否划算取决于精度损失能否接受——这是本周 P1 可选项的原因，样本量小时量化精度评估本身不够可靠，不强制要求。
- 资料：https://docs.openvino.ai/2024/openvino-workflow/running-inference/optimize-inference.html 、https://docs.openvino.ai/2024/openvino-workflow/model-optimization.html （NNCF量化）

## 6. 执行步骤

### Step 1 · 延迟/吞吐量统计模块

`src/defectdetect/benchmark.py`：

```python
import argparse
import logging
import statistics
import time

from .logging_setup import setup_logging
from .openvino_infer import get_compiled_model, preprocess

log = logging.getLogger(__name__)


def benchmark(xml_path: str, image_path: str, n_runs: int = 50, warmup: int = 5) -> dict:
    compiled = get_compiled_model(xml_path)
    input_tensor, _ = preprocess(image_path)

    for _ in range(warmup):
        compiled([input_tensor])

    latencies = []
    for _ in range(n_runs):
        start = time.perf_counter()
        compiled([input_tensor])
        latencies.append((time.perf_counter() - start) * 1000)

    latencies.sort()
    mean_latency = statistics.mean(latencies)
    p95_latency = latencies[int(len(latencies) * 0.95)]
    throughput = 1000 / mean_latency

    return {
        "mean_latency_ms": mean_latency,
        "p95_latency_ms": p95_latency,
        "throughput_fps": throughput,
        "n_runs": n_runs,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--xml", default="models/openvino_ir/defect_yolo.xml")
    parser.add_argument("--image", required=True)
    parser.add_argument("--n-runs", type=int, default=50)
    args = parser.parse_args()
    setup_logging()

    result = benchmark(args.xml, args.image, args.n_runs)
    log.info(
        "平均延迟=%.2fms P95延迟=%.2fms 吞吐量=%.1f张/秒 (n=%d)",
        result["mean_latency_ms"], result["p95_latency_ms"], result["throughput_fps"], result["n_runs"],
    )


if __name__ == "__main__":
    main()
```

```bash
poetry run python -m defectdetect.benchmark --image data/test_holdout/t1.jpg
```

### Step 2 · 线程数配置对比

```python
import openvino as ov

core = ov.Core()
model = core.read_model("models/openvino_ir/defect_yolo.xml")

for threads in [1, 2, 4]:
    compiled = core.compile_model(model, "CPU", config={"INFERENCE_NUM_THREADS": threads})
    # 用和 benchmark.py 相同的方式测延迟，对比不同 threads 配置
```

### Step 3 · （可选）INT8 量化

参考 OpenVINO NNCF 官方文档用少量校准数据对模型做 post-training quantization，量化后重跑 benchmark.py 和 Week31 的漏检/误检统计对比。若时间紧张，本步骤可以只记录「计划尝试但本周未完成，列入下阶段待办」。

### Step 4 · 性能报告

`docs/reports/inference_performance_report.md`：

```markdown
# 推理性能报告

## 测试环境
CPU: <型号>，内存: <大小>，OpenVINO版本: <版本>

## 三方案耗时对比（单张图，CPU）

| 方案 | 平均延迟(ms) | P95延迟(ms) | 吞吐量(张/秒) |
| --- | --- | --- | --- |
| 传统视觉（phase_01 pipeline） | x | x | x |
| PyTorch YOLO | x | x | x |
| OpenVINO YOLO | x | x | x |

## 线程数配置对比

| 线程数 | 平均延迟(ms) |
| --- | --- |
| 1 | x |
| 2 | x |
| 4 | x |

## 结论
OpenVINO 相比原生 PyTorch 推理延迟降低约 X%，满足模拟产线节拍需求（假设节拍要求 < Xms）。
```

### Step 5 · 单测 + 提交

`tests/test_benchmark.py`：

```python
import statistics


def test_p95_calculation():
    values = sorted(range(1, 101))  # 1..100
    p95 = values[int(len(values) * 0.95)]
    assert p95 == 96
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week35): inference latency/throughput benchmarking + performance report"
git push
```
