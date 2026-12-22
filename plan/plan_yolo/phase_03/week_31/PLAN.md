# Week 31 PLAN · 推理调优（Phase03 · 第8月 · 第3周）

## 0. 本周只做一件事

调优 YOLO 推理的 NMS/置信度阈值，用 Week27 的评估思路量化漏检/误检权衡，确定一组适合本场景的推理参数。

不碰：传统视觉 vs AI 方案最终对比材料整理（Week32）。本周只专注模型推理参数本身。

## 1. 资产锚点

- 项目2 交付前的关键调优环节（phase_03 week_31 README）。
- 本周之后多出来的东西：`src/defectdetect/tune_threshold.py` + 一份置信度阈值 vs 漏检/误检数量的扫描报告。

## 2. 起点（前置确认）

```bash
cd ~/lab/defect-detect
poetry run pytest -q
ls runs/detect/defect_v1/weights/best.pt
cat data/yolo_dataset/data.yaml
```

## 3. 验收清单

- [ ] 准备一个独立的小测试集（不在训练/验证集中出现过的图，哪怕只有 10-15 张，每张人工标注「真实是否有缺陷+具体位置」作为 ground truth）
- [ ] `src/defectdetect/tune_threshold.py` 对一组置信度阈值（如 0.1, 0.25, 0.4, 0.6）分别跑推理，统计每个阈值下的漏检数（该有检测到但没检测到）和误检数（不该检测到但检测到/检测到但类别错）
- [ ] 输出一张「阈值 vs 漏检数/误检数」的对照表，能看出阈值升高漏检增多、误检减少的权衡关系
- [ ] 结合业务场景（工业质检通常更不能接受漏检）明确选定一个阈值，并写清楚选择理由
- [ ] 了解 NMS（非极大值抑制）`iou` 参数的作用：同一缺陷被重复框出多次时如何去重，测试调整 `iou` 参数对重复框数量的影响
- [ ] `tests/test_tune_threshold.py` 覆盖漏检/误检统计函数本身（给定预测框和真实框列表，能正确计算 IOU 匹配并统计漏检误检数）
- [ ] `docs/notes/week31.md` 记录最终选定的推理参数（conf、iou）+ 权衡依据
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 60min | P0 | 准备独立测试集 + 人工标注 ground truth |
| 工作日晚 ×1 | 90min | P0 | IOU 匹配 + 漏检/误检统计函数 |
| 工作日晚 ×1 | 60min | P0 | 多阈值扫描 + 结果整理 |
| 周末 ×1 | 60min | P0 | NMS iou 参数测试 + 最终参数选定 |
| 周末 ×1 | 30min | P1 | 单测 + 笔记 + 推送 |

时间不足时最低保留：至少测试 2-3 个置信度阈值并记录漏检/误检数量变化（NMS iou 参数测试可延后）。

## 5. 本周学习要点

- 置信度阈值（`conf`）过滤掉模型打分低于该值的检测框：阈值越高，只保留模型"更确信"的检测，误检（假阳性）会减少，但同时会把一些置信度不够高的真实缺陷也过滤掉，导致漏检（假阴性）增多——这是一个此消彼长的权衡，没有"万能最优值"，要结合业务场景选择。
- NMS（Non-Maximum Suppression）用 IOU 阈值（`iou` 参数）判断两个检测框是否"指向同一个目标"：IOU 超过该阈值时只保留置信度最高的一个框，丢弃重叠的其他框；`iou` 设得太低会把本该是同一缺陷的多个框误判成不同目标（重复计数），设得太高可能把真实挨得很近的两个独立缺陷误合并成一个。
- 评估漏检/误检要用 IOU 匹配算法：预测框和真实框的 IOU 超过某阈值（通常 0.5）才算"匹配上"，没匹配上的真实框算漏检，没匹配上的预测框算误检。
- 工业质检场景的业务原则（TARGET.md 延伸）：漏检一个真实缺陷流出到客户手里的代价（质量投诉/退货），通常远大于误检一个合格品（增加一次人工复检成本）；这决定了本场景应该倾向选择较低的置信度阈值（容忍更多误检换取更少漏检），除非客户明确说明误检成本也很高。
- 资料：https://docs.ultralytics.com/guides/model-evaluation-insights/ 、https://docs.ultralytics.com/usage/cfg/ （conf/iou 参数说明）

## 6. 执行步骤

### Step 1 · 准备独立测试集

挑选/新拍 10-15 张（训练验证集之外的）样品图，人工记录每张图「真实是否有缺陷、缺陷类型、大致位置」，存成简单 json：

```json
[
  {"image": "data/test_holdout/t1.jpg", "gt_boxes": [{"class_id": 0, "xyxy": [120, 80, 180, 140]}]},
  {"image": "data/test_holdout/t2.jpg", "gt_boxes": []}
]
```

### Step 2 · 漏检/误检统计模块

`src/defectdetect/tune_threshold.py`：

```python
import argparse
import json
import logging

from .logging_setup import setup_logging
from .yolo_infer import infer

log = logging.getLogger(__name__)


def iou(box_a: list[float], box_b: list[float]) -> float:
    xa1, ya1, xa2, ya2 = box_a
    xb1, yb1, xb2, yb2 = box_b
    inter_x1, inter_y1 = max(xa1, xb1), max(ya1, yb1)
    inter_x2, inter_y2 = min(xa2, xb2), min(ya2, yb2)
    inter_area = max(0, inter_x2 - inter_x1) * max(0, inter_y2 - inter_y1)
    area_a = (xa2 - xa1) * (ya2 - ya1)
    area_b = (xb2 - xb1) * (yb2 - yb1)
    union = area_a + area_b - inter_area
    return inter_area / union if union else 0.0


def count_errors(predictions: list[dict], gt_boxes: list[dict], iou_thresh: float = 0.5) -> tuple[int, int]:
    matched_gt = set()
    false_positives = 0
    for pred in predictions:
        matched = False
        for i, gt in enumerate(gt_boxes):
            if i in matched_gt:
                continue
            if iou(pred["xyxy"], gt["xyxy"]) >= iou_thresh and pred["class_id"] == gt["class_id"]:
                matched_gt.add(i)
                matched = True
                break
        if not matched:
            false_positives += 1
    false_negatives = len(gt_boxes) - len(matched_gt)
    return false_negatives, false_positives


def scan_thresholds(model_path: str, test_set_path: str, conf_values: list[float]) -> None:
    test_set = json.loads(open(test_set_path).read())
    for conf in conf_values:
        total_fn, total_fp = 0, 0
        for item in test_set:
            preds = infer(model_path, item["image"], conf=conf)
            fn, fp = count_errors(preds, item["gt_boxes"])
            total_fn += fn
            total_fp += fp
        log.info("conf=%.2f -> 漏检(FN)=%d 误检(FP)=%d", conf, total_fn, total_fp)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="runs/detect/defect_v1/weights/best.pt")
    parser.add_argument("--test-set", default="data/test_holdout/ground_truth.json")
    args = parser.parse_args()
    setup_logging()
    scan_thresholds(args.model, args.test_set, [0.1, 0.25, 0.4, 0.6])


if __name__ == "__main__":
    main()
```

```bash
poetry run python -m defectdetect.tune_threshold
```

### Step 3 · NMS iou 参数测试

```bash
poetry run yolo detect predict model=runs/detect/defect_v1/weights/best.pt source=data/test_holdout/t1.jpg conf=0.25 iou=0.3 save=True
poetry run yolo detect predict model=runs/detect/defect_v1/weights/best.pt source=data/test_holdout/t1.jpg conf=0.25 iou=0.7 save=True
```

对比两组结果中重复框的数量，记录观察。

### Step 4 · 单测 + 提交

`tests/test_tune_threshold.py`：

```python
from defectdetect.tune_threshold import count_errors, iou


def test_iou_identical_boxes():
    assert iou([0, 0, 10, 10], [0, 0, 10, 10]) == 1.0


def test_count_errors_perfect_match():
    preds = [{"class_id": 0, "xyxy": [10, 10, 50, 50]}]
    gt = [{"class_id": 0, "xyxy": [10, 10, 50, 50]}]
    fn, fp = count_errors(preds, gt)
    assert fn == 0 and fp == 0
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week31): confidence/NMS threshold tuning with FN/FP trade-off analysis"
git push
```
