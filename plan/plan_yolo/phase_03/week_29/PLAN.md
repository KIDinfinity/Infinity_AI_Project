# Week 29 PLAN · YOLO 标注（Phase03 · 第8月 · 第1周）

## 0. 本周只做一件事

用标注工具给划痕/缺料缺陷样本打 YOLO 格式的检测框标注，产出一份格式规范、可直接用于训练的数据集。

不碰：YOLO 训练本身（Week30）。本周止步于「标注数据集准备完成」。

## 1. 资产锚点

- Week30 训练的直接输入（phase_03 week_29 README）。
- 本周之后多出来的东西：`data/yolo_dataset/`（images/labels + data.yaml）+ 标注工具使用记录。

## 2. 起点（前置确认）

```bash
cd ~/lab/defect-detect
ls data/defects/scratch data/defects/blackdot   # Week25 已有的分类样本，本周基础上追加定位标注
```

## 3. 验收清单

- [ ] 选定并安装一个标注工具（推荐 [labelImg](https://github.com/HumanSignal/labelImg) 或 [LabelStudio](https://labelstud.io/) 任一，YOLO 格式导出支持好即可），记录选择理由
- [ ] 对 scratch/blackdot 两类缺陷样本（可以复用 Week25-28 的图，重新标注缺陷区域的检测框），加上新拍的若干张图，总计标注 ≥40 张（每类 ≥20 张，含缺陷框，若干张无缺陷图作为负样本）
- [ ] 标注格式规范：`data/yolo_dataset/images/{train,val}/`、`data/yolo_dataset/labels/{train,val}/`，每张图对应一个同名 `.txt` 标注文件（YOLO 格式：`class_id x_center y_center width height`，均为归一化 0-1 值）
- [ ] `data/yolo_dataset/data.yaml` 定义类别（`names: [scratch, blackdot]`）和训练/验证集路径
- [ ] 按 80/20 划分训练/验证集，验证集至少覆盖两个类别各若干张
- [ ] 写一个校验脚本，检查：每个标注文件的类别 ID 在合法范围内、坐标值在 [0,1] 区间、每张图片都有对应标注文件（或明确是负样本无标注）
- [ ] `docs/notes/week29.md` 记录标注规范（标注框是否贴合缺陷边界、最小/最大框尺寸经验）+ 标注工具使用心得
- [ ] 已提交并推送（图片数据量大可选择性提交，标注文件和 data.yaml 必须提交）

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 45min | P0 | 安装标注工具 + 熟悉操作 |
| 工作日晚 ×1 | 90min | P0 | 标注 scratch 类样本 |
| 工作日晚 ×1 | 90min | P0 | 标注 blackdot 类样本 + 补拍负样本 |
| 周末 ×1 | 60min | P0 | 数据集划分 + data.yaml + 校验脚本 |
| 周末 ×1 | 30min | P1 | 笔记 + 推送 |

时间不足时最低保留：每类至少标注 15 张（总量可以压缩，但两类都要覆盖）+ data.yaml 配置正确（校验脚本可以简化为手动抽查几个文件）。

## 5. 本周学习要点

- YOLO 标注格式 `class_id x_center y_center width height` 全部是相对图像宽高的归一化值（0-1），而不是绝对像素坐标，这是和很多其他标注格式（如 COCO 的绝对像素 `[x,y,w,h]`）的关键区别，标注工具通常会自动处理转换，但手写校验脚本时要注意。
- 标注质量比数量更重要：标注框要尽量贴合缺陷实际边界（太大会引入背景噪声让模型学错特征，太小会漏掉缺陷边缘部分），标注前先定好「框到什么程度算贴合」的个人标准并保持一致。
- 负样本（无缺陷的正常图，不加任何标注框）在目标检测训练里同样重要：让模型学会「这张图没有需要检测的东西」，减少在正常图上误报。
- labelImg 操作足够简单（画框+选类别+保存），LabelStudio 功能更全但配置稍复杂，样本量不大（几十张）选 labelImg 上手更快，是「够用即可」原则的体现。
- 资料：https://github.com/HumanSignal/labelImg 、https://docs.ultralytics.com/datasets/detect/

## 6. 执行步骤

### Step 1 · 安装标注工具

```bash
pip install labelImg
labelImg
```

打开后设置输出格式为 YOLO（工具界面里有格式切换按钮），指定图片目录和标注输出目录。

### Step 2 · 标注

对每张 scratch/blackdot 样本图画出缺陷区域的矩形框，保存后会在对应目录生成同名 `.txt` 标注文件。补拍若干正常无缺陷的图作为负样本（不画框，保存一个空标注文件或干脆不生成标注文件，取决于训练框架约定，本项目用 Ultralytics YOLO 的约定是：无目标的图可以没有对应 txt 文件）。

### Step 3 · 数据集组织 + data.yaml

```bash
mkdir -p data/yolo_dataset/images/{train,val} data/yolo_dataset/labels/{train,val}
# 按 80/20 把标注好的图片+标注文件分别移动到 train/val 目录
```

`data/yolo_dataset/data.yaml`：

```yaml
path: data/yolo_dataset
train: images/train
val: images/val
names:
  0: scratch
  1: blackdot
```

### Step 4 · 校验脚本

`scripts/validate_yolo_labels.py`（辅助脚本，不打包进主包）：

```python
import sys
from pathlib import Path

label_dir = Path(sys.argv[1])
errors = []
for txt_path in label_dir.glob("*.txt"):
    for line_no, line in enumerate(txt_path.read_text().splitlines(), 1):
        parts = line.split()
        if len(parts) != 5:
            errors.append(f"{txt_path}:{line_no} 字段数不为5")
            continue
        cls_id, x, y, w, h = parts
        if not (0 <= float(x) <= 1 and 0 <= float(y) <= 1 and 0 <= float(w) <= 1 and 0 <= float(h) <= 1):
            errors.append(f"{txt_path}:{line_no} 坐标超出[0,1]")

if errors:
    print("发现问题:")
    for e in errors:
        print(" ", e)
    sys.exit(1)
print("全部标注文件格式正确")
```

```bash
python scripts/validate_yolo_labels.py data/yolo_dataset/labels/train
python scripts/validate_yolo_labels.py data/yolo_dataset/labels/val
```

### Step 5 · 提交

```bash
git add -A
git commit -m "feat(week29): YOLO-format defect annotation dataset (scratch/blackdot)"
git push
```
