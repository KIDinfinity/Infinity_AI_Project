# Week 34 PLAN · 推理 API（Phase03 · 第9月 · 第2周）

## 0. 本周只做一件事

用 OpenVINO 推理 API 实现同步推理（含预处理/后处理，输出检测框），验证推理结果和 PyTorch/ONNX 原模型一致。

不碰：延迟/吞吐量性能测试（Week35）。本周只保证「推理结果正确」，不测性能。

## 1. 资产锚点

- 为 Week35 性能评估提供可运行的推理脚本（phase_03 week_34 README）。
- 本周之后多出来的东西：`src/defectdetect/openvino_infer.py`（完整推理封装：预处理→推理→NMS后处理）。

## 2. 起点（前置确认）

```bash
cd ~/lab/defect-detect
poetry run pytest -q
poetry run python -m defectdetect.openvino_check   # 确认 Week33 IR 模型可加载
```

## 3. 验收清单

- [ ] `src/defectdetect/openvino_infer.py` 实现完整推理流程：读图 → resize+归一化预处理（和训练时一致）→ `compiled_model(input)` 同步推理 → 解析 YOLO 输出格式 → NMS 后处理 → 输出检测框列表
- [ ] 对同一张测试图，分别用 Week30 的 PyTorch 模型（`model.predict`）和本周的 OpenVINO 推理，比较检测框位置/类别/置信度是否基本一致（允许小数点后的误差，框位置误差 <2像素，置信度误差 <0.05）
- [ ] CLI `poetry run python -m defectdetect.openvino_infer --image <图片>` 跑通并打印检测结果
- [ ] 画出带检测框标注的输出图，和 PyTorch 版本输出的标注图对比，目视确认一致
- [ ] `tests/test_openvino_infer.py` 覆盖预处理函数（输出 shape 正确）和后处理函数（NMS 逻辑正确性，复用 Week31 的 iou 函数思路）
- [ ] `docs/notes/week34.md` 记录 YOLO 输出格式的后处理细节（输出 tensor 的维度含义、如何解析出框坐标/类别/置信度）
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 90min | P0 | 预处理函数（resize+归一化，和训练一致） |
| 工作日晚 ×1 | 90min | P0 | 推理调用 + YOLO 输出格式后处理（解析+NMS） |
| 工作日晚 ×1 | 60min | P0 | PyTorch vs OpenVINO 结果一致性验证 |
| 周末 ×1 | 60min | P0 | CLI 封装 + 标注图输出对比 |
| 周末 ×1 | 30min | P1 | 单测 + 笔记 + 推送 |

时间不足时最低保留：推理能跑通并输出检测框（即使没有做完整的一致性数值对比，至少目视确认标注图位置合理）。

## 5. 本周学习要点

- OpenVINO 推理的标准调用模式：`core = Core()` → `model = core.read_model(xml)` → `compiled = core.compile_model(model, "CPU")` → `result = compiled([input_tensor])`；`compiled_model` 可以复用多次推理，不需要每次重新编译（这点对 Week35 性能测试很重要）。
- YOLOv8 的原始输出是一个 `(1, 4+num_classes, num_anchors)` 形状的 tensor（没有内置 NMS），需要手写后处理：转置、按置信度过滤、做 NMS 去重——Ultralytics 的 `model.predict()` 内部已经封装了这些步骤，但直接调用 OpenVINO 的 `compiled_model` 拿到的是原始输出，必须自己实现这部分逻辑（或用 Ultralytics 提供的 OpenVINO 导出+推理封装，如果官方支持直接用 `YOLO("model.xml")` 推理可以省去手写后处理，优先尝试该方式再决定是否要手写）。
- 预处理一致性是推理正确性的关键：训练时用了 `Resize + Normalize`，部署推理时必须用完全一致的预处理（包括 resize 的插值方法、归一化的均值方差），任何细微差异都可能导致推理结果偏差。
- 验证两套推理 pipeline（PyTorch vs OpenVINO）一致性是部署阶段的必要步骤，能提前发现预处理/后处理实现上的 bug，避免「模型转换成功了但推理结果不对」这种隐蔽问题流入生产。
- 资料：https://docs.openvino.ai/2024/openvino-workflow/running-inference.html 、https://docs.ultralytics.com/integrations/openvino/ （Ultralytics 官方 OpenVINO 集成，优先尝试复用）

## 6. 执行步骤

### Step 1 · 优先尝试 Ultralytics 官方 OpenVINO 集成（更简单）

```bash
poetry run python -c "
from ultralytics import YOLO
model = YOLO('models/openvino_ir/defect_yolo.xml')  # Ultralytics 可直接加载 OpenVINO IR
results = model.predict('data/test_holdout/t1.jpg', conf=0.25)
print(results[0].boxes)
"
```

若该方式可行（Ultralytics 内部处理好了预处理和后处理），直接复用，无需手写后处理，大幅节省本周时间，把省下的时间用于 Step3 的一致性验证。

### Step 2 · 手写推理封装（若 Step1 方式不满足需求，或想理解底层原理）

`src/defectdetect/openvino_infer.py`：

```python
import argparse
import logging

import cv2
import numpy as np
import openvino as ov

from .logging_setup import setup_logging
from .tune_threshold import iou

log = logging.getLogger(__name__)

_core = ov.Core()
_compiled = None


def get_compiled_model(xml_path: str):
    global _compiled
    if _compiled is None:
        model = _core.read_model(xml_path)
        _compiled = _core.compile_model(model, "CPU")
    return _compiled


def preprocess(image_path: str, size: int = 640) -> tuple[np.ndarray, np.ndarray]:
    img = cv2.imread(image_path)
    resized = cv2.resize(img, (size, size))
    rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
    normalized = rgb.astype(np.float32) / 255.0
    tensor = normalized.transpose(2, 0, 1)[np.newaxis, ...]
    return tensor, img


def postprocess(output: np.ndarray, conf_thresh: float = 0.25, iou_thresh: float = 0.5) -> list[dict]:
    # 输出形状通常为 (1, 4+num_classes, num_anchors)，需转置为 (num_anchors, 4+num_classes)
    predictions = output[0].T
    boxes = []
    for pred in predictions:
        cx, cy, w, h = pred[:4]
        class_scores = pred[4:]
        class_id = int(np.argmax(class_scores))
        conf = float(class_scores[class_id])
        if conf < conf_thresh:
            continue
        x1, y1, x2, y2 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
        boxes.append({"class_id": class_id, "confidence": conf, "xyxy": [x1, y1, x2, y2]})

    boxes.sort(key=lambda b: -b["confidence"])
    kept = []
    for box in boxes:
        if all(iou(box["xyxy"], k["xyxy"]) < iou_thresh for k in kept):
            kept.append(box)
    return kept


def infer(xml_path: str, image_path: str, conf: float = 0.25) -> list[dict]:
    compiled = get_compiled_model(xml_path)
    input_tensor, _original = preprocess(image_path)
    output = compiled([input_tensor])[compiled.output(0)]
    return postprocess(output, conf_thresh=conf)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--xml", default="models/openvino_ir/defect_yolo.xml")
    parser.add_argument("--image", required=True)
    args = parser.parse_args()
    setup_logging()
    detections = infer(args.xml, args.image)
    log.info("OpenVINO 推理检测到 %d 个目标: %s", len(detections), detections)


if __name__ == "__main__":
    main()
```

### Step 3 · 一致性验证

```bash
poetry run python -m defectdetect.yolo_infer --image data/test_holdout/t1.jpg          # PyTorch 版本（Week30）
poetry run python -m defectdetect.openvino_infer --image data/test_holdout/t1.jpg      # OpenVINO 版本
```

对比两次输出的检测框坐标/类别/置信度，记录差异到 `docs/notes/week34.md`。

### Step 4 · 单测 + 提交

`tests/test_openvino_infer.py`：

```python
import numpy as np

from defectdetect.openvino_infer import postprocess, preprocess


def test_preprocess_output_shape():
    tensor, original = preprocess("data/test_holdout/t1.jpg")
    assert tensor.shape == (1, 3, 640, 640)


def test_postprocess_filters_low_confidence():
    # 构造一个单一预测，置信度低于阈值应被过滤
    fake_output = np.zeros((1, 6, 1), dtype=np.float32)
    fake_output[0, :4, 0] = [100, 100, 20, 20]
    fake_output[0, 4, 0] = 0.1  # 低置信度
    boxes = postprocess(fake_output, conf_thresh=0.25)
    assert len(boxes) == 0
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week34): OpenVINO synchronous inference with pre/post-processing + consistency check"
git push
```
