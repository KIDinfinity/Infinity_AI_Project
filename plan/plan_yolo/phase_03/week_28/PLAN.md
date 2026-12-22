# Week 28 PLAN · 缺陷分类模型训练 + 导出（Phase03 · 第7月 · 第4周）

## 0. 本周只做一件事

用增强后的数据正式训练一版缺陷分类模型，确认评估指标达标后导出 ONNX，并开始收集商家难检缺陷样本评估哪些适合 AI 方案。

不碰：YOLO 目标检测（Week29起）。本周的分类模型只判断「整张图属于哪一类」，不做缺陷定位。

## 1. 资产锚点

- 月7里程碑：缺陷分类模型 + ONNX 导出（phase_03 week_28 README）。
- 本周之后多出来的东西：`models/resnet18_defect_final.onnx` + ONNX 推理验证脚本 + 商家难检缺陷样本收集记录。

## 2. 起点（前置确认）

```bash
cd ~/lab/defect-detect
poetry run pytest -q
poetry add onnx onnxruntime
poetry run python -m defectdetect.evaluate   # 回顾 Week27 的基线指标
```

## 3. 验收清单

- [ ] 用增强 transform 正式训练（可以适当增加 epoch 数到 10-20，观察验证指标是否进一步提升且不过拟合——若验证 loss 开始上升而训练 loss 继续下降说明过拟合，及时早停）
- [ ] 最终模型在验证集上的宏平均 F1（macro F1）达到一个可接受水平（结合样本量，目标 ≥0.7，样本太少难以保证绝对数值时至少要明显优于随机基线）
- [ ] `src/defectdetect/export_onnx.py` 用 `torch.onnx.export` 导出模型，输入 `(1, 3, 224, 224)`
- [ ] 导出后用 `onnxruntime` 跑一次推理，对比 PyTorch 原模型和 ONNX 模型在同一张图上的输出是否一致（数值误差 <1e-3）
- [ ] 联系 Week20-24 对接过的商家（或新开发渠道），收集 3-5 张商家描述的「难检测缺陷」样本图或详细文字描述，记录到 `docs/biz/hard_defects.md`，初步评估每个案例「传统视觉能不能做、AI能不能做、值不值得投入」
- [ ] `tests/test_export_onnx.py` 覆盖导出流程本身不报错 + 文件确实生成
- [ ] `docs/notes/week28.md` 记录最终模型的评估报告摘要 + 过拟合/欠拟合观察
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 75min | P0 | 正式训练（更多 epoch，观察过拟合） |
| 工作日晚 ×1 | 60min | P0 | ONNX 导出 + 一致性验证 |
| 工作日晚 ×1 | 60min | P0 | 评估报告整理归档 |
| 周末 ×1 | 75min | P0 | 商家难检缺陷样本收集 + 初步可行性评估 |
| 周末 ×1 | 30min | P1 | 单测 + 推送 |

时间不足时最低保留：训练出一版模型 + ONNX导出验证通过（商家样本收集可以先记录文字描述，图片样本后续补）。

## 5. 本周学习要点

- 判断过拟合的直接信号：训练 loss 持续下降但验证 loss（或验证准确率）不再提升甚至变差；小样本数据集下过拟合风险更高，适当的数据增强（Week27）和早停（在验证指标最好的那个 epoch 保存模型，而不是用最后一个 epoch）是常见应对手段。
- `torch.onnx.export(model, dummy_input, path, input_names=[...], output_names=[...], opset_version=...)`：`opset_version` 决定 ONNX 算子集版本，过低可能不支持某些新算子，过高可能和后续 OpenVINO 转换工具版本不兼容，一般选 11-13 之间比较稳妥，具体以转换时是否报错为准。
- ONNX 模型和原模型输出的数值一致性验证非常重要：导出过程中的算子支持差异、动态输入维度处理不当，都可能导致推理结果偏差，必须在部署前验证。
- 商家描述的「难检缺陷」要分类评估：如果本质还是「形状/尺寸」类异常，传统视觉（成本更低）可能已经够用；只有「颜色细微差异、复杂纹理、不规则划痕」这类传统视觉参数调不出稳定阈值的场景，才真正需要 AI 方案——这是给客户建议时的专业判断依据，也呼应 TARGET.md「传统视觉优先」原则。
- 资料：https://pytorch.org/docs/stable/onnx.html 、https://onnxruntime.ai/docs/

## 6. 执行步骤

### Step 1 · 正式训练（引入早停思路）

在 `train.py` 基础上加一个「保存验证集上最优模型」的逻辑：

```python
best_val_acc = 0.0
for epoch in range(epochs):
    # ...训练...
    # ...验证，算出 val_acc...
    if val_acc > best_val_acc:
        best_val_acc = val_acc
        torch.save(model.state_dict(), out_path)
        log.info("epoch=%d 刷新最优 val_acc=%.3f，已保存", epoch + 1, val_acc)
```

```bash
poetry run python -m defectdetect.train --epochs 15 --out models/resnet18_defect_final.pt
poetry run python -m defectdetect.evaluate --model models/resnet18_defect_final.pt
```

### Step 2 · ONNX 导出

`src/defectdetect/export_onnx.py`：

```python
import argparse
import logging

import numpy as np
import onnxruntime as ort
import torch

from .dataset import CLASSES
from .logging_setup import setup_logging
from .train import build_model

log = logging.getLogger(__name__)


def export(model_path: str, onnx_path: str) -> None:
    model = build_model(num_classes=len(CLASSES))
    model.load_state_dict(torch.load(model_path, map_location="cpu"))
    model.eval()

    dummy = torch.randn(1, 3, 224, 224)
    torch.onnx.export(
        model, dummy, onnx_path,
        input_names=["input"], output_names=["logits"],
        dynamic_axes={"input": {0: "batch"}, "logits": {0: "batch"}},
        opset_version=12,
    )
    log.info("ONNX 已导出至 %s", onnx_path)

    # 一致性验证
    with torch.no_grad():
        torch_out = model(dummy).numpy()
    sess = ort.InferenceSession(onnx_path)
    onnx_out = sess.run(None, {"input": dummy.numpy()})[0]
    max_diff = float(np.abs(torch_out - onnx_out).max())
    log.info("PyTorch vs ONNX 最大输出差异=%.6f", max_diff)
    assert max_diff < 1e-3, "ONNX 导出结果与原模型不一致，请检查"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="models/resnet18_defect_final.pt")
    parser.add_argument("--out", default="models/resnet18_defect_final.onnx")
    args = parser.parse_args()
    setup_logging()
    export(args.model, args.out)


if __name__ == "__main__":
    main()
```

```bash
poetry run python -m defectdetect.export_onnx
```

### Step 3 · 商家难检缺陷样本收集

`docs/biz/hard_defects.md`：

```markdown
| 商家 | 缺陷描述 | 样本图(有/无) | 初步判断：传统视觉/AI/待定 | 备注 |
| --- | --- | --- | --- | --- |
```

### Step 4 · 单测 + 提交

`tests/test_export_onnx.py`：

```python
from pathlib import Path

from defectdetect.export_onnx import export


def test_export_creates_onnx_file(tmp_path):
    out_path = tmp_path / "model.onnx"
    export("models/resnet18_defect_final.pt", str(out_path))
    assert out_path.exists()
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week28): final defect classifier training + ONNX export + hard-defect sample collection"
git push
```
