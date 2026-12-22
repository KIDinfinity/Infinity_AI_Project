# Week 30 PLAN · YOLO 训练（Phase03 · 第8月 · 第2周）

## 0. 本周只做一件事

用 Ultralytics YOLO 在 Week29 的标注数据集上跑通训练流程，验证模型收敛（loss 下降、验证集 mAP 不为 0）。

不碰：推理阈值调优/漏检误检权衡（Week31）。本周先用默认参数训练出一版能用的模型。

## 1. 资产锚点

- 项目2 核心模型产出（phase_03 week_30 README）。
- 本周之后多出来的东西：`runs/detect/train*/weights/best.pt` + 训练日志/曲线图。

## 2. 起点（前置确认）

```bash
cd ~/lab/defect-detect
poetry add ultralytics
cat data/yolo_dataset/data.yaml
```

## 3. 验收清单

- [ ] `poetry run yolo detect train data=data/yolo_dataset/data.yaml model=yolov8n.pt epochs=50 imgsz=640` 能跑通（CPU 训练会慢，样本量小 epoch 数可以先减到 20-30 验证流程）
- [ ] 训练过程中 `train/box_loss`、`train/cls_loss` 整体呈下降趋势（`runs/detect/train*/results.csv` 或自动生成的 `results.png` 曲线图可查看）
- [ ] 验证集 `mAP50` 不为 0（样本量小，数值可能不高，但应明显高于随机水平，证明模型确实学到了东西）
- [ ] `best.pt` 权重文件生成，用它对 1-2 张新样品图做推理，能画出检测框（即使置信度不高也算验证通过，调优在 Week31）
- [ ] `src/defectdetect/yolo_infer.py` 封装一个简单推理函数/CLI，输入图片路径输出检测框列表
- [ ] `tests/test_yolo_infer.py` 覆盖推理函数能正常调用并返回预期结构（不要求检测到目标，只验证接口形态）
- [ ] `docs/notes/week30.md` 记录训练耗时、最终 loss/mAP 数值、CPU 训练的可行性评估（是否需要考虑云端GPU/本地显卡）
- [ ] 已提交并推送（`runs/` 目录体积大，建议 `.gitignore` 忽略，只提交 `best.pt` 或记录复现命令）

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 45min | P0 | Ultralytics 安装 + 跑通一次最小训练（少量 epoch 验证流程无误） |
| 工作日晚 ×1 | 90min | P0 | 正式训练（增加 epoch），观察 loss/mAP 曲线 |
| 工作日晚 ×1 | 60min | P0 | 用 best.pt 对新图推理验证 |
| 周末 ×1 | 75min | P0 | 封装推理函数/CLI + 评估 CPU 训练耗时是否可接受 |
| 周末 ×1 | 30min | P1 | 单测 + 笔记 + 推送 |

时间不足时最低保留：跑通一次训练流程（哪怕 epoch 数很少）+ 用 best.pt 推理出至少一张图有检测框（证明 pipeline 走通，精度优化留到 Week31）。

## 5. 本周学习要点

- Ultralytics YOLO（v8及以上）把训练/推理/导出都封装进统一 CLI（`yolo detect train/predict/export`）和 Python API，比早期 YOLOv3-5 手写训练脚本简单得多，适合本阶段「先跑通流程」的目标。
- `yolov8n.pt`（nano）是参数量最小的预训练模型，CPU 训练/推理速度相对最快，适合本地笔记本/台式机没有独立 GPU 的情况下先验证流程；如果后续样本量增加、训练耗时过长难以接受，可以考虑用云端 GPU（Colab/按需租用）临时训练。
- `mAP50` 是目标检测最常用的综合指标（IOU阈值0.5下的平均精度），样本量小时数值天然偏低且波动大，本周目标是「验证流程走通、模型确实在学习」而非追求高数值，精度提升会在后续阅读更多样本和调优中逐步改善。
- 训练结果默认保存在 `runs/detect/train/` 下（多次训练会累加 train2, train3...），`weights/best.pt`（验证集上表现最好的权重）和 `weights/last.pt`（最后一个epoch权重）要分清楚用途，部署通常用 `best.pt`。
- 资料：https://docs.ultralytics.com/modes/train/ 、https://docs.ultralytics.com/modes/predict/

## 6. 执行步骤

### Step 1 · 安装 + 最小验证训练

```bash
poetry add ultralytics
poetry run yolo detect train data=data/yolo_dataset/data.yaml model=yolov8n.pt epochs=3 imgsz=640 project=runs/detect name=smoke_test
```

确认命令跑通、无报错，输出 `runs/detect/smoke_test/weights/best.pt`。

### Step 2 · 正式训练

```bash
poetry run yolo detect train data=data/yolo_dataset/data.yaml model=yolov8n.pt epochs=50 imgsz=640 project=runs/detect name=defect_v1
```

训练完成后查看：

```bash
cat runs/detect/defect_v1/results.csv | tail -5
open runs/detect/defect_v1/results.png   # 查看 loss/mAP 曲线（macOS），Linux 用对应图片查看器
```

### Step 3 · 推理验证 + 封装

```bash
poetry run yolo detect predict model=runs/detect/defect_v1/weights/best.pt source=data/defects/scratch/sample1.jpg save=True
```

`src/defectdetect/yolo_infer.py`：

```python
import argparse
import logging

from ultralytics import YOLO

from .logging_setup import setup_logging

log = logging.getLogger(__name__)


def infer(model_path: str, image_path: str, conf: float = 0.25) -> list[dict]:
    model = YOLO(model_path)
    results = model.predict(image_path, conf=conf, verbose=False)
    detections = []
    for box in results[0].boxes:
        detections.append({
            "class_id": int(box.cls.item()),
            "confidence": float(box.conf.item()),
            "xyxy": box.xyxy.tolist()[0],
        })
    return detections


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="runs/detect/defect_v1/weights/best.pt")
    parser.add_argument("--image", required=True)
    parser.add_argument("--conf", type=float, default=0.25)
    args = parser.parse_args()
    setup_logging()

    detections = infer(args.model, args.image, args.conf)
    log.info("检测到 %d 个目标: %s", len(detections), detections)


if __name__ == "__main__":
    main()
```

```bash
poetry run python -m defectdetect.yolo_infer --image data/defects/blackdot/sample2.jpg
```

### Step 4 · 单测 + 提交

`tests/test_yolo_infer.py`：

```python
from defectdetect.yolo_infer import infer


def test_infer_returns_list():
    detections = infer("runs/detect/defect_v1/weights/best.pt", "data/defects/scratch/sample1.jpg")
    assert isinstance(detections, list)
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week30): YOLO detection training pipeline + inference wrapper"
git push
```
