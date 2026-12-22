# Week 26 PLAN · 迁移学习 + 分类任务（Phase03 · 第7月 · 第2周）

## 0. 本周只做一件事

用预训练模型（如 ResNet18）做迁移学习，在 Week25 的小样本数据集上跑通「训练→验证」的完整流程，验证模型能学到区分三类的能力（即便样本少、精度有限）。

不碰：数据增强/评估指标细化（Week27）。本周先跑通最简单的训练循环，不追求精度。

## 1. 资产锚点

- 为 Week28 缺陷分类模型训练做准备（phase_03 week_26 README）。
- 本周之后多出来的东西：`src/defectdetect/train.py` + 一个跑通的训练日志（loss 下降曲线）。

## 2. 起点（前置确认）

```bash
cd ~/lab/defect-detect
poetry run pytest -q
poetry run python -c "import torchvision.models as m; print(m.resnet18(weights='DEFAULT'))" | head -5
```

## 3. 验收清单

- [ ] 用 `torchvision.models.resnet18(weights="DEFAULT")` 加载预训练模型，替换最后一层全连接层输出为 3 类（`model.fc = nn.Linear(model.fc.in_features, 3)`）
- [ ] 划分训练/验证集（如 80/20），`src/defectdetect/train.py` 实现完整训练循环（前向、loss、反向、optimizer.step）
- [ ] 训练 ≥5 个 epoch，打印每个 epoch 的训练 loss 和验证准确率，loss 应整体呈下降趋势（即使样本少会有波动）
- [ ] 验证集准确率明显高于随机猜测基线（3类随机猜测基线约33%），哪怕只到 60-70% 也算本周验收通过（精度优化在 Week27-28）
- [ ] 训练好的模型权重保存到 `models/resnet18_defect_v1.pt`
- [ ] `tests/test_train.py` 覆盖模型前向传播：给定一个 batch 的假数据，输出 shape 应为 `(batch_size, 3)`
- [ ] `docs/notes/week26.md` 记录：为什么选迁移学习而不是从零训练（小样本过拟合风险）、冻结了哪些层/全部微调
- [ ] 已提交并推送（`models/*.pt` 视文件大小决定是否提交，建议先提交验证 workflow，后续大模型文件可用 .gitignore 排除并记录下载/复现方式）

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 60min | P0 | 加载预训练模型 + 替换输出层 |
| 工作日晚 ×1 | 90min | P0 | 训练/验证集划分 + 训练循环实现 |
| 工作日晚 ×1 | 60min | P0 | 跑通训练，观察 loss/准确率曲线 |
| 周末 ×1 | 60min | P0 | 调整（如冻结/解冻层、学习率）提升验证准确率 |
| 周末 ×1 | 45min | P1 | 单测 + 笔记 + 推送 |

时间不足时最低保留：跑通一次完整训练循环并看到 loss 下降趋势（精度调优可以放到 Week27-28 持续改进）。

## 5. 本周学习要点

- 迁移学习的核心思路：预训练模型（在 ImageNet 等大数据集上训练过）已经学到了通用的图像特征（边缘、纹理、形状），只需要替换最后的分类层并用自己的小数据集微调，就能在样本量很小的情况下取得不错效果，远比从零训练稳定。
- 两种迁移学习策略：（1）冻结除最后一层外的全部参数，只训练新的分类头，适合样本极少；（2）解冻全部或部分层做微调（fine-tuning），适合样本稍多且和预训练数据差异较大的场景。本周先尝试策略（1）更简单稳定。
- 训练循环的标准模式：`optimizer.zero_grad()` → `outputs = model(inputs)` → `loss = criterion(outputs, labels)` → `loss.backward()` → `optimizer.step()`；验证阶段要用 `model.eval()` + `torch.no_grad()` 关闭梯度计算和 dropout/batchnorm 的训练行为。
- 样本量极小（几十张）时，验证准确率的波动会很大，不要因为某一个 epoch 准确率下降就慌，关注多个 epoch 的整体趋势。
- 资料：https://pytorch.org/tutorials/beginner/transfer_learning_tutorial.html 、https://pytorch.org/vision/stable/models.html

## 6. 执行步骤

### Step 1 · 加载预训练模型

```python
import torch.nn as nn
import torchvision.models as models

model = models.resnet18(weights="DEFAULT")
for param in model.parameters():
    param.requires_grad = False  # 先冻结，只训练新分类头

model.fc = nn.Linear(model.fc.in_features, 3)  # 新分类头默认 requires_grad=True
```

### Step 2 · 训练脚本

`src/defectdetect/train.py`：

```python
import argparse
import logging

import torch
import torch.nn as nn
import torchvision.models as models
from torch.utils.data import DataLoader, random_split

from .dataset import DefectDataset
from .logging_setup import setup_logging

log = logging.getLogger(__name__)


def build_model(num_classes: int = 3, freeze_backbone: bool = True) -> nn.Module:
    model = models.resnet18(weights="DEFAULT")
    if freeze_backbone:
        for param in model.parameters():
            param.requires_grad = False
    model.fc = nn.Linear(model.fc.in_features, num_classes)
    return model


def train(data_dir: str, epochs: int, out_path: str) -> None:
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    dataset = DefectDataset(data_dir)
    val_size = max(1, int(len(dataset) * 0.2))
    train_ds, val_ds = random_split(dataset, [len(dataset) - val_size, val_size])
    train_loader = DataLoader(train_ds, batch_size=8, shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=8)

    model = build_model().to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.fc.parameters(), lr=1e-3)

    for epoch in range(epochs):
        model.train()
        total_loss = 0.0
        for images, labels in train_loader:
            images, labels = images.to(device), labels.to(device)
            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()

        model.eval()
        correct, total = 0, 0
        with torch.no_grad():
            for images, labels in val_loader:
                images, labels = images.to(device), labels.to(device)
                outputs = model(images)
                preds = outputs.argmax(dim=1)
                correct += (preds == labels).sum().item()
                total += labels.size(0)
        val_acc = correct / total if total else 0.0
        log.info("epoch=%d train_loss=%.4f val_acc=%.3f", epoch + 1, total_loss / len(train_loader), val_acc)

    torch.save(model.state_dict(), out_path)
    log.info("模型已保存至 %s", out_path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="data/defects")
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--out", default="models/resnet18_defect_v1.pt")
    args = parser.parse_args()
    setup_logging()
    train(args.data_dir, args.epochs, args.out)


if __name__ == "__main__":
    main()
```

```bash
mkdir -p models
poetry run python -m defectdetect.train --epochs 5
```

### Step 3 · 单测 + 提交

`tests/test_train.py`：

```python
import torch

from defectdetect.train import build_model


def test_model_forward_output_shape():
    model = build_model(num_classes=3)
    model.eval()
    dummy = torch.randn(4, 3, 224, 224)
    out = model(dummy)
    assert out.shape == (4, 3)
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week26): transfer learning classification training loop"
git push
```
