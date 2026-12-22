# Week 08 PLAN · 整合 Demo + 副业动作（Phase01 · 第2月 · 第4周）

## 0. 本周只做一件事

把滤波 + 阈值 + 形态学 + 轮廓串成一条完整 pipeline 脚本，加一个简单的 OK/NG 判定规则（面积/圆度在参考范围内即 OK），拍摄演示视频发给意向商家。

不碰：Canny/模板匹配（Week09-10）。本周 OK/NG 判定只用「面积 + 圆度」两个简单特征，不引入新算法。

## 1. 资产锚点

- 第2月里程碑达成：轮廓提取 Demo（实现简单 OK/NG 判定），作品集/副业演示素材（TARGET.md M1 前置 + phase_01 README）。
- 本周之后多出来的东西：`src/visionlab/pipeline.py`（一条命令跑完全流程）+ 1 段演示视频 + 发给商家的记录。

## 2. 起点（前置确认）

```bash
cd ~/lab/vision-lab
poetry run pytest -q
ls data/sample_outputs/contours/   # 确认 Week07 产出还在
cat docs/biz/outreach.md           # 确认 Week04 联系过的商家名单
```

## 3. 验收清单

- [ ] `poetry run python -m visionlab.pipeline --src <图片> --dst <输出>` 一条命令跑完：读图 → 灰度 → 滤波 → 自适应阈值 → 形态学开运算 → 轮廓筛选 → OK/NG 判定 → 标注保存
- [ ] OK/NG 判定规则明确写在代码里并可配置（如 `area` 在 `[ref_area*0.85, ref_area*1.15]` 且 `circularity` ≥ 阈值则 OK，否则 NG），参考值来自对一个「标准品」测量
- [ ] 对 ≥5 张图（含 Week05 三种光照 + 至少 1 张人为制造的「坏品」，如用不同形状零件冒充）跑 pipeline，OK/NG 判定结果符合预期（坏品判 NG，好品判 OK）
- [ ] 输出图上同时标注 OK/NG 文字 + 判定依据的数值（面积、圆度）
- [ ] 拍摄 1 段 1-2 分钟演示视频（实拍样品 → 运行脚本 → 看到 OK/NG 结果），发给 Week04 联系过的意向商家
- [ ] `docs/biz/outreach.md` 新增一列记录「是否发送演示视频」「商家反馈」
- [ ] `tests/test_pipeline.py` 覆盖判定函数本身（给定面积/圆度直接判断 OK/NG，不依赖真实图片）
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 75min | P0 | pipeline.py 串联 Week05-07 的函数 |
| 工作日晚 ×1 | 75min | P0 | OK/NG 判定规则（面积 + 圆度） + 参考值标定 |
| 工作日晚 ×1 | 60min | P0 | 多样本（含坏品）验证判定准确性 |
| 周末 ×1 | 60min | P0 | 拍摄演示视频 + 发给商家 |
| 周末 ×1 | 45min | P1 | 单测 + 记录反馈 + 推送 |

时间不足时最低保留：pipeline 跑通 + OK/NG 判定（至少跑 1 好 1 坏两个样本验证）+ 演示视频拍摄发送（优先级不能降，是副业根基）。

## 5. 本周学习要点

- 圆度公式 `4π·面积/周长²`，完美圆为 1，越不规则越接近 0；判定圆形零件（垫片/密封圈）是否变形/破损时很实用。
- 判定阈值不要拍脑袋定：先对 1 个确认合格的「标准品」多拍几张算出面积/圆度均值作为参考（ref），容差范围（如 ±15%）留出相机角度/距离的正常波动空间，容差太紧会把合格品也判 NG。
- 光照降级原则（TARGET.md）：Demo 遇到光照问题优先物理调整（挪灯、加遮光板），不要在算法参数上无限调参，演示videos 更看重「流程走通 + 讲清楚适用边界」而不是 100% 准确率。
- 给商家看 Demo 时讲清楚「这是传统视觉方案，低成本但只认外形尺寸类缺陷；复杂花纹/颜色类缺陷需要后续 AI 方案」，管理预期，为 Q3 项目2埋伏笔。
- 资料：复用 Week05-07 已读过的 OpenCV 轮廓/阈值文档，无新增。

## 6. 执行步骤

### Step 1 · pipeline 整合

`src/visionlab/pipeline.py`：

```python
import argparse
import logging
import math

import cv2
import numpy as np

from .imaging.contours import find_filtered_contours
from .imaging.filter_threshold import adaptive_binarize, denoise
from .imaging.io_utils import read_image, save_image
from .imaging.morphology import apply_open
from .logging_setup import setup_logging

log = logging.getLogger(__name__)


def circularity(cnt: np.ndarray) -> float:
    area = cv2.contourArea(cnt)
    perimeter = cv2.arcLength(cnt, True)
    if perimeter == 0:
        return 0.0
    return float(4 * math.pi * area / (perimeter ** 2))


def judge(area: float, circ: float, ref_area: float, min_circularity: float = 0.7,
          area_tolerance: float = 0.15) -> tuple[bool, str]:
    area_ok = abs(area - ref_area) / ref_area <= area_tolerance
    circ_ok = circ >= min_circularity
    ok = area_ok and circ_ok
    reason = f"area={area:.0f}(ref={ref_area:.0f}) circularity={circ:.2f}"
    return ok, reason


def run(src: str, dst: str, ref_area: float, min_area: float = 200.0) -> None:
    img = read_image(src)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    denoised = denoise(gray, "gaussian")
    binary = adaptive_binarize(denoised)
    cleaned = apply_open(binary, ksize=3)
    contours = find_filtered_contours(cleaned, min_area)

    out = img.copy()
    for cnt in contours:
        area = cv2.contourArea(cnt)
        circ = circularity(cnt)
        ok, reason = judge(area, circ, ref_area)
        x, y, w, h = cv2.boundingRect(cnt)
        color = (0, 200, 0) if ok else (0, 0, 255)
        label = "OK" if ok else "NG"
        cv2.rectangle(out, (x, y), (x + w, y + h), color, 2)
        cv2.putText(out, f"{label} {reason}", (x, max(y - 10, 10)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        log.info("%s: %s", label, reason)

    save_image(out, dst)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", required=True)
    parser.add_argument("--dst", required=True)
    parser.add_argument("--ref-area", type=float, required=True, help="标准品参考面积")
    parser.add_argument("--min-area", type=float, default=200.0)
    args = parser.parse_args()
    setup_logging()
    run(args.src, args.dst, args.ref_area, args.min_area)


if __name__ == "__main__":
    main()
```

### Step 2 · 标定参考值 + 批量验证

```bash
# 1. 先对标准品跑一遍 contours.py（Week07 脚本），从日志里读出「轮廓面积」作为 ref-area
poetry run python -m visionlab.imaging.contours --binary ... --original data/sample.jpg --dst /tmp/check.jpg

# 2. 用这个面积值跑 pipeline，对好品/坏品各测试
poetry run python -m visionlab.pipeline --src data/samples/good1.jpg --dst data/sample_outputs/pipeline/good1.jpg --ref-area 4500
poetry run python -m visionlab.pipeline --src data/samples/bad1.jpg --dst data/sample_outputs/pipeline/bad1.jpg --ref-area 4500
```

确认好品标 OK、坏品（故意放错零件或残缺样品）标 NG；若好品被误判 NG，适当放宽 `area_tolerance` 或重新标定 `ref-area`。

### Step 3 · 演示视频 + 商家触达

用手机录制 1-2 分钟视频：摆好样品 → 运行 pipeline 命令 → 展示输出图上的 OK/NG 标注，口述一句「这是用传统图像处理做的低成本方案」。

发给 Week04 `docs/biz/outreach.md` 中记录的商家，更新记录：

```markdown
| 商家 | 品类 | 渠道 | 日期 | 是否回复 | 是否发送演示视频 | 反馈 |
```

### Step 4 · 单测 + 提交

`tests/test_pipeline.py`：

```python
from visionlab.pipeline import judge


def test_judge_ok_within_tolerance():
    ok, _ = judge(area=4600, circ=0.9, ref_area=4500)
    assert ok is True


def test_judge_ng_area_out_of_range():
    ok, _ = judge(area=3000, circ=0.9, ref_area=4500)
    assert ok is False


def test_judge_ng_low_circularity():
    ok, _ = judge(area=4500, circ=0.3, ref_area=4500)
    assert ok is False
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week08): end-to-end pipeline with OK/NG judgement + demo video outreach"
git push
```
