# Week 27 PLAN · 数据增强 + 评估指标（Phase03 · 第7月 · 第3周）

## 0. 本周只做一件事

给训练数据加数据增强（旋转/翻转/亮度扰动），实现 Precision/Recall/F1 评估报告，处理类别不平衡问题，验证指标比 Week26 的简单准确率更能反映模型真实表现。

不碰：正式模型训练+ONNX导出（Week28）。本周只完善训练/评估工具链本身。

## 1. 资产锚点

- 后续 YOLO 调优（Week31）复用同一套评估逻辑（phase_03 week_27 README）。
- 本周之后多出来的东西：`src/defectdetect/augment.py` + `src/defectdetect/evaluate.py` + 一份含 Precision/Recall/F1 的评估报告。

## 2. 起点（前置确认）

```bash
cd ~/lab/defect-detect
poetry run pytest -q
ls models/resnet18_defect_v1.pt   # Week26 训练好的模型
poetry add scikit-learn
```

## 3. 验收清单

- [ ] `src/defectdetect/augment.py` 用 `torchvision.transforms` 增加随机旋转（±15°）、水平翻转、亮度/对比度扰动（`ColorJitter`），组合进训练用的 transform pipeline
- [ ] 统计 `data/defects/` 各类别样本数，若明显不均衡（如某类样本数是另一类的 2 倍以上），用过采样（复制少数类样本）或加权 loss（`CrossEntropyLoss(weight=...)`）处理
- [ ] `src/defectdetect/evaluate.py` 实现：对验证集跑推理，用 `sklearn.metrics.classification_report` 或手写公式输出每类的 Precision/Recall/F1，以及混淆矩阵
- [ ] 用增强后的数据重新训练（复用 Week26 train.py，接入增强 transform），对比增强前后验证集 Precision/Recall/F1 的变化，记录到报告
- [ ] 混淆矩阵能清楚看出模型最容易混淆哪两类（如 scratch 和 blackdot 互相误判），写进笔记分析原因
- [ ] `tests/test_evaluate.py` 覆盖评估函数在已知预测/真实标签上计算出正确的 Precision/Recall
- [ ] `docs/notes/week27.md` 记录类别不平衡处理方式选择理由 + 增强前后指标对比表
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 60min | P0 | 数据增强 transform 实现 |
| 工作日晚 ×1 | 75min | P0 | 类别不平衡统计 + 处理方案实现 |
| 工作日晚 ×1 | 90min | P0 | evaluate.py（Precision/Recall/F1/混淆矩阵） |
| 周末 ×1 | 60min | P0 | 增强前后对比训练+评估 |
| 周末 ×1 | 45min | P1 | 单测 + 笔记 + 推送 |

时间不足时最低保留：evaluate.py 跑通并输出 Precision/Recall/F1（数据增强和类别不平衡处理可以简化为只实现一项先验证效果）。

## 5. 本周学习要点

- 准确率（accuracy）在类别不平衡时具有误导性：如果 70% 样本是「正常」类，模型全部预测「正常」也能拿到 70% 准确率，但对缺陷检测毫无意义；Precision/Recall/F1 分别衡量「预测为某类里有多少预测对了」和「真实某类里有多少被找出来了」，更能反映真实能力。
- 工业缺陷检测场景通常更看重 Recall（漏检率的反面）：漏检一个真实缺陷品流入下一道工序的代价，通常远高于误判一个合格品（误检，之后人工复检即可发现）。评估报告应该明确标注「本场景更看重哪个指标」。
- 数据增强（旋转/翻转/亮度扰动）本质是「用计算方式模拟真实世界的变化」，弥补小样本数据集覆盖不全的问题，但不能凭空制造「真实缺陷特征」，仍需要真实样本打底。
- 类别不平衡两种常见处理：过采样（复制少数类，简单但可能过拟合到被复制的样本）、加权 loss（给少数类更大的 loss 权重，模型学习时更关注分错它们的代价）；样本量很小时过采样更直观，样本量稍大后加权 loss 更合适。
- 资料：https://scikit-learn.org/stable/modules/generated/sklearn.metrics.classification_report.html 、https://pytorch.org/vision/stable/transforms.html

## 6. 执行步骤

### Step 1 · 数据增强

`src/defectdetect/augment.py`：

```python
from torchvision import transforms

TRAIN_TRANSFORM = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(15),
    transforms.ColorJitter(brightness=0.2, contrast=0.2),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])

EVAL_TRANSFORM = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])
```

训练时 `DefectDataset(data_dir, transform=TRAIN_TRANSFORM)`，验证时用 `EVAL_TRANSFORM`（不加随机增强，保证评估结果稳定可复现）。

### Step 2 · 类别不平衡处理

```bash
poetry run python -c "
from pathlib import Path
for cls in ['normal', 'scratch', 'blackdot']:
    n = len(list(Path(f'data/defects/{cls}').glob('*.jpg')))
    print(cls, n)
"
```

若不均衡，在 `train.py` 的 `CrossEntropyLoss` 加权重：

```python
import torch

class_counts = torch.tensor([15, 20, 12])  # 按实际统计结果填
weights = class_counts.sum() / (len(class_counts) * class_counts)
criterion = nn.CrossEntropyLoss(weight=weights.to(device))
```

### Step 3 · 评估模块

`src/defectdetect/evaluate.py`：

```python
import argparse
import logging

import torch
from sklearn.metrics import classification_report, confusion_matrix
from torch.utils.data import DataLoader

from .augment import EVAL_TRANSFORM
from .dataset import CLASSES, DefectDataset
from .logging_setup import setup_logging
from .train import build_model

log = logging.getLogger(__name__)


def evaluate(model_path: str, data_dir: str) -> None:
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    dataset = DefectDataset(data_dir, transform=EVAL_TRANSFORM)
    loader = DataLoader(dataset, batch_size=8)

    model = build_model(num_classes=len(CLASSES))
    model.load_state_dict(torch.load(model_path, map_location=device))
    model.to(device).eval()

    all_preds, all_labels = [], []
    with torch.no_grad():
        for images, labels in loader:
            images = images.to(device)
            preds = model(images).argmax(dim=1).cpu()
            all_preds.extend(preds.tolist())
            all_labels.extend(labels.tolist())

    report = classification_report(all_labels, all_preds, target_names=CLASSES, zero_division=0)
    cm = confusion_matrix(all_labels, all_preds)
    log.info("分类报告:\n%s", report)
    log.info("混淆矩阵:\n%s", cm)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="models/resnet18_defect_v1.pt")
    parser.add_argument("--data-dir", default="data/defects")
    args = parser.parse_args()
    setup_logging()
    evaluate(args.model, args.data_dir)


if __name__ == "__main__":
    main()
```

```bash
poetry run python -m defectdetect.evaluate
```

### Step 4 · 单测 + 提交

`tests/test_evaluate.py`：

```python
from sklearn.metrics import precision_score, recall_score


def test_precision_recall_known_case():
    y_true = [0, 0, 1, 1]
    y_pred = [0, 1, 1, 1]
    assert precision_score(y_true, y_pred, pos_label=1) == 2 / 3
    assert recall_score(y_true, y_pred, pos_label=1) == 1.0
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week27): data augmentation + class imbalance handling + precision/recall/f1 evaluation"
git push
```
