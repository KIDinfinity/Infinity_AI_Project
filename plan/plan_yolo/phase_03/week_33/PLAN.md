# Week 33 PLAN · ONNX 转 IR（Phase03 · 第9月 · 第1周）

## 0. 本周只做一件事

把 Week30 训练好的 YOLO 模型导出 ONNX 并转换为 OpenVINO IR 格式，确认模型能被 OpenVINO 正确加载。

不碰：推理 API 调用/性能测试（Week34-35）。本周止步于「转换成功 + 能加载」。

## 1. 资产锚点

- OpenVINO 部署链路的第一步（phase_03 week_33 README）。
- 本周之后多出来的东西：`models/defect_yolo.onnx` + `models/openvino_ir/`（.xml + .bin）。

## 2. 起点（前置确认）

```bash
cd ~/lab/defect-detect
ls runs/detect/defect_v1/weights/best.pt
poetry add openvino openvino-dev
poetry run python -c "import openvino; print(openvino.__version__)"
```

## 3. 验收清单

- [ ] 用 Ultralytics 自带导出功能把 `best.pt` 导出为 ONNX（`yolo export model=... format=onnx`），确认导出文件可用 `onnxruntime` 正常加载推理（复用 Week28 验证一致性的思路）
- [ ] 用 OpenVINO 的模型转换工具（`ovc` 命令行或 Python API `openvino.convert_model`）把 ONNX 转换为 IR 格式（`.xml` + `.bin`）
- [ ] `src/defectdetect/openvino_check.py` 用 `openvino.Core().read_model()` + `compile_model()` 加载转换后的 IR 模型，确认加载无报错
- [ ] 对比转换前后模型输入输出的 shape/dtype 是否符合预期（排查常见的动态维度处理问题）
- [ ] `tests/test_openvino_check.py` 覆盖 IR 模型加载函数能正常调用不抛异常
- [ ] `docs/notes/week33.md` 记录转换命令、遇到的报错及解决方式（若有）
- [ ] 已提交并推送（模型二进制文件视大小决定是否提交，建议提交并记录文件大小，若过大则 `.gitignore` 并记录复现命令）

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 60min | P0 | Ultralytics 导出 ONNX + 验证 |
| 工作日晚 ×1 | 90min | P0 | ONNX 转 OpenVINO IR |
| 工作日晚 ×1 | 60min | P0 | IR 模型加载验证 + shape/dtype 检查 |
| 周末 ×1 | 45min | P1 | 单测 + 笔记 + 推送 |

时间不足时最低保留：ONNX 导出 + IR 转换命令跑通（加载验证和 shape 检查可以简化但不能跳过，否则无法确认转换真正成功）。

## 5. 本周学习要点

- OpenVINO 的模型转换工具历经几次改名（`mo` → `ovc`），当前推荐用 `ovc model.onnx` 命令行工具，或 Python API `openvino.convert_model(onnx_path)` + `openvino.save_model(ov_model, output_path)`，具体以安装的 OpenVINO 版本文档为准。
- IR（Intermediate Representation）格式由两个文件组成：`.xml`（描述网络结构）和 `.bin`（存储权重数据），两个文件必须放在一起、文件名一致（除后缀），`Core().read_model("model.xml")` 会自动找同名的 `.bin`。
- Ultralytics YOLO 导出 ONNX 时要注意：训练时如果用了动态输入尺寸，部署时建议固定输入尺寸（如 640×640）更有利于后续推理优化，减少动态 shape 带来的复杂度。
- `openvino.Core().compile_model(model, device_name="CPU")` 是真正把模型编译到目标设备（CPU/GPU/NPU）执行推理前的准备步骤，和单纯 `read_model` 读取结构是两个阶段，Week34 会用到编译后的模型做实际推理。
- 资料：https://docs.openvino.ai/2024/openvino-workflow/model-preparation.html 、https://docs.ultralytics.com/modes/export/

## 6. 执行步骤

### Step 1 · 导出 ONNX

```bash
poetry run yolo export model=runs/detect/defect_v1/weights/best.pt format=onnx imgsz=640
# 生成 runs/detect/defect_v1/weights/best.onnx
cp runs/detect/defect_v1/weights/best.onnx models/defect_yolo.onnx
```

验证 ONNX 可加载：

```bash
poetry run python -c "
import onnxruntime as ort
sess = ort.InferenceSession('models/defect_yolo.onnx')
print('输入:', [(i.name, i.shape) for i in sess.get_inputs()])
print('输出:', [(o.name, o.shape) for o in sess.get_outputs()])
"
```

### Step 2 · ONNX 转 OpenVINO IR

```bash
poetry run ovc models/defect_yolo.onnx --output_model models/openvino_ir/defect_yolo
# 或用 Python API:
poetry run python -c "
import openvino as ov
model = ov.convert_model('models/defect_yolo.onnx')
ov.save_model(model, 'models/openvino_ir/defect_yolo.xml')
"
ls -la models/openvino_ir/
```

### Step 3 · IR 模型加载验证

`src/defectdetect/openvino_check.py`：

```python
import argparse
import logging

import openvino as ov

from .logging_setup import setup_logging

log = logging.getLogger(__name__)


def check_ir_model(xml_path: str) -> None:
    core = ov.Core()
    model = core.read_model(xml_path)
    compiled = core.compile_model(model, "CPU")

    for inp in compiled.inputs:
        log.info("输入: name=%s shape=%s dtype=%s", inp.any_name, inp.shape, inp.element_type)
    for out in compiled.outputs:
        log.info("输出: name=%s shape=%s dtype=%s", out.any_name, out.shape, out.element_type)
    log.info("IR 模型加载成功: %s", xml_path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--xml", default="models/openvino_ir/defect_yolo.xml")
    args = parser.parse_args()
    setup_logging()
    check_ir_model(args.xml)


if __name__ == "__main__":
    main()
```

```bash
poetry run python -m defectdetect.openvino_check
```

### Step 4 · 单测 + 提交

`tests/test_openvino_check.py`：

```python
from defectdetect.openvino_check import check_ir_model


def test_ir_model_loads_without_error():
    check_ir_model("models/openvino_ir/defect_yolo.xml")  # 不抛异常即通过
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week33): export YOLO to ONNX and convert to OpenVINO IR"
git push
```
