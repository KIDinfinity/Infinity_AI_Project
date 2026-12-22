# Week 20 PLAN · 误差分析 + 商家测试（Phase02 · 第5月 · 第4周）

## 0. 本周只做一件事

对同一样品重复拍摄测量 ≥10 次做重复性误差分析（均值/标准差/极差），给 1 家意向商家做免费样品测试并输出第一份正式客户测试报告。

不碰：FastAPI/Web/Docker 封装（Week21起）。本周止步于「测量算法本身的可信度证明」和「客户交付物」。

## 1. 资产锚点

- 月5里程碑：测量算法核心模块完成 + 首份客户测试报告（phase_02 week_20 README）。
- 本周之后多出来的东西：`src/dimmeasure/repeatability.py` + `docs/reports/repeatability_report.md` + 第一份客户测试报告 PDF/MD。

## 2. 起点（前置确认）

```bash
cd ~/lab/dim-measure
poetry run pytest -q
poetry run python -m dimmeasure.measure --src data/samples/gaskets/sample1.jpg --calib configs/calib_params.json --scale configs/pixel_scale.json --nominal-od 20.0 --tolerance 0.5
```

## 3. 验收清单

- [ ] 固定拍摄条件（相机/支架/光源不动）下对同一个样品连续拍摄 ≥10 张照片，逐一跑测量脚本
- [ ] `src/dimmeasure/repeatability.py` 统计这组测量值的均值、标准差、极差（max-min），输出到 `docs/reports/repeatability_report.md`
- [ ] 标准差相对均值的变异系数（CV = 标准差/均值）< 2%（工业测量系统常见的重复性参考标准，若超过需分析原因：对焦不稳/光照波动/取点误差）
- [ ] 若 CV 超标，排查并至少尝试 1 项改进（如固定对焦环、加遮光罩减少环境光干扰），重新测一组对比改进前后效果
- [ ] 联系 Week16 同步进度的商家（或新开发 1 家），拿到真实样品（或用已采购的样品代替），完成一次完整测量，输出客户可读的测试报告（非代码/日志形式，是给外行看的文档）
- [ ] 客户测试报告包含：测试目的、测试方法说明（非技术语言）、测量结果表格、重复性数据、结论和建议
- [ ] `tests/test_repeatability.py` 覆盖统计函数（均值/标准差/CV 计算正确性）
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 60min | P0 | repeatability 统计函数 |
| 工作日晚 ×1 | 75min | P0 | 固定条件连续拍摄 10 张 + 批量测量 |
| 工作日晚 ×1 | 60min | P0 | 分析结果，若 CV 超标排查改进 |
| 周末 ×1 | 90min | P0 | 商家样品测试 + 客户测试报告撰写 |
| 周末 ×1 | 30min | P1 | 单测 + 推送 |

时间不足时最低保留：重复性测试数据 + CV 计算（哪怕超标也先记录现象，改进可留到下阶段）+ 客户测试报告初稿（哪怕用已有样品代替真实商家样品）。

## 5. 本周学习要点

- 变异系数 CV = 标准差/均值，是衡量「相对波动」的标准指标，比单纯看标准差更有意义（不同尺寸量级的样品标准差不能直接比较，CV 可以）。
- 重复性误差的主要来源：对焦（每次手动对焦会有微小差异）、光照（哪怕同一光源，环境光波动也会影响阈值分割边界）、取点/边缘检测的像素级抖动（轮廓边界本身在阈值分割时有 1-2 像素的不确定性）。
- 给客户看的报告和自己看的技术笔记要用不同语言：客户报告应该聚焦「结论是什么、能不能用、风险在哪」，技术细节（算法实现）不需要展开。
- 真实商家测试是检验「实验室条件下测得准」是否能迁移到「客户真实样品/环境」的关键一步——常见落差：客户样品表面反光/脏污程度和自己准备的样品不同，可能需要现场微调阈值参数。
- 资料：无新增外部资料，统计方法为基础描述性统计。

## 6. 执行步骤

### Step 1 · 重复性统计模块

`src/dimmeasure/repeatability.py`：

```python
import argparse
import logging
import statistics

from .logging_setup import setup_logging

log = logging.getLogger(__name__)


def analyze(measurements: list[float]) -> dict:
    mean = statistics.mean(measurements)
    stdev = statistics.stdev(measurements) if len(measurements) > 1 else 0.0
    cv = stdev / mean if mean else 0.0
    return {
        "mean": mean,
        "stdev": stdev,
        "cv_percent": cv * 100,
        "range": max(measurements) - min(measurements),
        "n": len(measurements),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--values", required=True, help="逗号分隔的测量值列表")
    args = parser.parse_args()
    setup_logging()
    values = [float(v) for v in args.values.split(",")]
    result = analyze(values)
    log.info(
        "n=%d mean=%.3f stdev=%.3f CV=%.2f%% range=%.3f",
        result["n"], result["mean"], result["stdev"], result["cv_percent"], result["range"],
    )


if __name__ == "__main__":
    main()
```

### Step 2 · 连续拍摄 + 统计

```bash
for i in $(seq 1 10); do
  poetry run python -m dimmeasure.measure --src "data/samples/repeat_test/shot_$i.jpg" \
    --calib configs/calib_params.json --scale configs/pixel_scale.json \
    --nominal-od 20.0 --tolerance 0.5
done
# 把 10 次日志里的 outer_diameter_mm 收集起来
poetry run python -m dimmeasure.repeatability --values "20.1,20.05,19.98,20.12,..."
```

把结果写入 `docs/reports/repeatability_report.md`，若 CV ≥2%，分析原因并做一次改进对比。

### Step 3 · 客户测试报告

`docs/reports/customer_test_report_<商家名>.md` 大致结构：

```markdown
# 零件尺寸测量 POC 测试报告

## 测试目的
验证基于相机图像的低成本尺寸测量方案在贵司 XX 零件上的可行性。

## 测试方法
使用佳能相机 + 固定支架拍摄样品，软件自动识别零件轮廓并计算外径/内径尺寸，
与标称尺寸比对，判断是否在公差范围内。

## 测量结果

| 样品编号 | 标称尺寸(mm) | 测量值(mm) | 公差(±mm) | 判定 |
| --- | --- | --- | --- | --- |
| 1 | 20.0 | 20.08 | 0.5 | OK |

## 重复性数据
同一样品连续测量10次：均值 xx mm，标准差 xx mm，变异系数 x.x%。

## 结论与建议
该方案在当前测试条件下测量稳定、误差可控，建议下一步...
```

### Step 4 · 单测 + 提交

`tests/test_repeatability.py`：

```python
from dimmeasure.repeatability import analyze


def test_analyze_basic_stats():
    result = analyze([20.0, 20.1, 19.9, 20.05])
    assert abs(result["mean"] - 20.0125) < 0.01
    assert result["n"] == 4
```

```bash
poetry run pytest -q
git add -A
git commit -m "feat(week20): repeatability analysis + first customer test report"
git push
```
