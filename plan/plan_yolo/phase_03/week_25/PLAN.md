# Week 25 PLAN · Tensor/Dataset/DataLoader（Phase03 · 第7月 · 第1周）

## 0. 本周只做一件事

补齐 PyTorch Tensor 基础操作，用自有样品图像（划痕/黑点/正常三类，哪怕数量不多）搭建自定义 `Dataset` + `DataLoader`，验证能正确批量加载图像和标签。

不碰：迁移学习/分类训练（Week26）。本周只到「能正确加载一个 batch 的数据」为止。

## 1. 资产锚点

- 项目2【表面缺陷检测系统】的地基（phase_03 week_25 README）。
- 本周之后多出来的东西：`~/lab/defect-detect` 新仓库 + `src/defectdetect/dataset.py` + 一批已整理分类的缺陷样本图。

## 2. 起点（前置确认）

```bash
cd ~/lab
ls dim-measure   # phase_02 项目作为脚手架参考
python3 --version
```

## 3. 验收清单

- [ ] `~/lab/defect-detect` 新仓库，复用脚手架结构（日志/配置/pytest），`poetry add torch torchvision pillow` 成功安装（CPU 版本即可，本阶段不要求 GPU）
- [ ] `data/defects/{normal,scratch,blackdot}/` 三类目录下各整理 ≥15 张图片（来自 phase_01/02 已采购的饰品/注塑件样品，拍摄或人为制造缺陷，如用记号笔画划痕、滴墨点模拟黑点）
- [ ] `src/defectdetect/dataset.py` 实现自定义 `torch.utils.data.Dataset` 子类，从目录结构自动推断标签
- [ ] `DataLoader(dataset, batch_size=8, shuffle=True)` 能正确输出 `(images, labels)`，`images.shape == (8, 3, H, W)`，`labels` 为对应整数类别
- [ ] Tensor 基础练习脚本（张量创建、reshape、维度操作、CPU/GPU设备判断）独立可运行
- [ ] `tests/test_dataset.py` 覆盖 Dataset 的 `__len__` 和 `__getitem__` 返回正确类型/形状
- [ ] `docs/notes/week25.md` 记录三类样本各自数量、拍摄/制造方式说明
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 60min | P0 | 新仓库骨架 + PyTorch 安装验证 |
| 工作日晚 ×1 | 90min | P0 | 整理/拍摄三类缺陷样本图 |
| 工作日晚 ×1 | 75min | P0 | Tensor 基础练习 + Dataset 类实现 |
| 周末 ×1 | 60min | P0 | DataLoader 验证 + 可视化检查一个 batch |
| 周末 ×1 | 45min | P1 | 单测 + 笔记 + 推送 |

时间不足时最低保留：样本整理（哪怕每类只有 10 张）+ Dataset/DataLoader 跑通一个 batch（Tensor 练习可以简化为几个核心操作）。

## 5. 本周学习要点

- `torch.utils.data.Dataset` 只需要实现 `__len__` 和 `__getitem__` 两个方法；`DataLoader` 负责批量组装、打乱顺序、多进程加载，二者职责分离，是 PyTorch 数据管道的标准模式。
- 图像进 Dataset 前通常要做 `transforms.Compose([Resize, ToTensor, Normalize])`：`ToTensor` 把 `(H,W,C)` 的 `uint8` numpy/PIL 图转成 `(C,H,W)` 的 `float32` Tensor 并归一化到 [0,1]，这和 OpenCV 默认的 `(H,W,C)` BGR uint8 完全不同，衔接时容易踩坑。
- 本阶段真实样本量很小（几十张），直接训练深度模型大概率过拟合——这是为什么 Week26 要用「预训练模型 + 迁移学习」而不是从零训练，提前有此认知有助于理解下周内容的必要性。
- 制造缺陷样本不是作弊：真实工业场景也常用「人工制造缺陷」扩充训练集（划痕用砂纸/刀片轻微划过表面，黑点用记号笔点），只要特征和真实缺陷相似即可，重点是后期要在真实缺陷上验证效果。
- 资料：https://pytorch.org/tutorials/beginner/basics/data_tutorial.html 、https://pytorch.org/tutorials/beginner/basics/tensorqs_tutorial.html

## 6. 执行步骤

### Step 1 · 新仓库骨架

```bash
cd ~/lab
mkdir defect-detect && cd defect-detect
git init
cp ../dim-measure/pyproject.toml .
poetry add torch torchvision pillow
mkdir -p src/defectdetect configs logs data/defects/{normal,scratch,blackdot} docs/notes tests
touch src/defectdetect/__init__.py
cp ../dim-measure/src/dimmeasure/logging_setup.py src/defectdetect/logging_setup.py
sed -i '' 's/dimmeasure/defectdetect/g' src/defectdetect/*.py 2>/dev/null || true
```

### Step 2 · 整理样本

用 phase_01/02 已有的饰品/注塑件样品拍摄：
- `normal/`：正常表面，无缺陷
- `scratch/`：用砂纸或刀片轻微划一道痕迹后拍摄（或寻找本身就有划痕的样品）
- `blackdot/`：用记号笔点一个小黑点，或寻找本身有黑点杂质的样品

每类 ≥15 张（可以同一个划痕/黑点样品从不同角度多拍几张增加数量）。

### Step 3 · Dataset 实现

`src/defectdetect/dataset.py`：

```python
from pathlib import Path

import torch
from PIL import Image
from torch.utils.data import Dataset
from torchvision import transforms

CLASSES = ["normal", "scratch", "blackdot"]

DEFAULT_TRANSFORM = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])


class DefectDataset(Dataset):
    def __init__(self, root: str, transform=DEFAULT_TRANSFORM):
        self.samples: list[tuple[Path, int]] = []
        self.transform = transform
        for idx, cls in enumerate(CLASSES):
            cls_dir = Path(root) / cls
            for img_path in cls_dir.glob("*.jpg"):
                self.samples.append((img_path, idx))

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, idx: int) -> tuple[torch.Tensor, int]:
        path, label = self.samples[idx]
        img = Image.open(path).convert("RGB")
        return self.transform(img), label
```

### Step 4 · DataLoader 验证

```python
from torch.utils.data import DataLoader
from defectdetect.dataset import DefectDataset

dataset = DefectDataset("data/defects")
loader = DataLoader(dataset, batch_size=8, shuffle=True)
images, labels = next(iter(loader))
print(images.shape, labels)  # 期望 torch.Size([8, 3, 224, 224])
```

```bash
poetry run python -c "
from torch.utils.data import DataLoader
from defectdetect.dataset import DefectDataset
ds = DefectDataset('data/defects')
print('样本总数:', len(ds))
loader = DataLoader(ds, batch_size=8, shuffle=True)
images, labels = next(iter(loader))
print('batch shape:', images.shape, 'labels:', labels)
"
```

### Step 5 · 单测 + 提交

`tests/test_dataset.py`：

```python
from defectdetect.dataset import DefectDataset


def test_dataset_len_and_getitem():
    ds = DefectDataset("data/defects")
    assert len(ds) > 0
    img, label = ds[0]
    assert img.shape == (3, 224, 224)
    assert isinstance(label, int)
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week25): project2 scaffold + custom Dataset/DataLoader for defect samples"
git remote add origin <your-repo-url>
git push -u origin main
```
