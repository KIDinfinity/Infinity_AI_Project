# Week 45 PLAN · 仓库/作品集包装（Phase04 · 第12月 · 第1周）

## 0. 本周只做一件事

统一三个作品集仓库的文档质量（README/演示视频/架构图/测试报告），确保每个仓库单独拿出来看都专业完整，具备直接对外展示的水平。

不碰：简历改写/面试题库（Week46）。本周只做仓库本身的包装。

## 1. 资产锚点

- 求职材料准备的第一步（phase_04 week_45 README）。
- 本周之后多出来的东西：三个仓库统一标准的 README 结构 + 演示视频整理到位 + 架构图可视化（可选用简单绘图工具代替纯文字）。

## 2. 起点（前置确认）

```bash
for repo in dim-measure defect-detect line-station; do
  echo "=== $repo ==="
  cd ~/lab/$repo && cat README.md | head -20
  cd ~/lab
done
```

## 3. 验收清单

- [ ] 三个仓库 README 统一结构：项目简介、核心能力、架构图、一键运行方式、演示视频链接/embed、测试报告链接、技术栈列表
- [ ] 每个仓库补充（或制作）一张可视化架构图（哪怕用 draw.io / excalidraw / mermaid 语法画一个流程图，比纯文字描述更专业，建议统一用 Mermaid 语法直接嵌入 Markdown，GitHub 原生渲染支持）
- [ ] 演示视频统一上传到某个可分享的平台（如 Bilibili/YouTube 不公开链接，或直接放在仓库里用 Git LFS /或放网盘链接），README 里有清晰入口
- [ ] 检查三个仓库的 `poetry install && pytest -q` 都能在全新 clone 后一次性跑通（模拟面试官/客户真实验证场景），发现任何环境问题本周修复
- [ ] 测试报告（重复性/方案对比/性能）统一放在各仓库的 `docs/reports/` 并在 README 做目录索引
- [ ] 三个仓库的 `.gitignore` 检查无误（不应提交大体积模型文件/数据集，除非已确认体积可接受且必要）
- [ ] 已提交并推送（三个仓库）

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 75min | P0 | dim-measure README 重写 + 架构图 |
| 工作日晚 ×1 | 75min | P0 | defect-detect README 重写 + 架构图 |
| 工作日晚 ×1 | 75min | P0 | line-station README 重写 + 架构图 |
| 周末 ×1 | 60min | P0 | 三仓库全新 clone 验证 + 修复环境问题 |
| 周末 ×1 | 30min | P1 | 视频/报告归档整理 + 推送 |

时间不足时最低保留：三个仓库 README 的"一键运行方式"章节必须准确可执行（这是面试官/客户验证的第一步，不能有偏差），架构图和视频可以酌情简化但不要完全跳过。

## 5. 本周学习要点

- Mermaid 语法可以直接写在 Markdown 代码块里（` ```mermaid `），GitHub/GitLab 都原生支持渲染成流程图，不需要额外工具截图嵌入，维护起来也比图片方便（改文字就能改图）。
- "全新 clone 验证"是检验 README 质量最可靠的方法：自己平时开发环境里可能有一些隐性的本地配置（手动装过的系统依赖、手动建过的目录），只有真正删掉本地环境重新按 README 操作一遍，才能发现这些隐性依赖。
- 求职/客户展示场景下，仓库的"第一印象"几乎全部来自 README：标题、徽章（可选）、一张清晰的架构图、一个能跑的命令，这几个元素决定了对方是否愿意继续深入了解。
- 资料：https://mermaid.js.org/syntax/flowchart.html

## 6. 执行步骤

### Step 1 · Mermaid 架构图示例（以 line-station 为例）

```markdown
## 架构

\`\`\`mermaid
flowchart LR
    A[相机采集/模拟] --> B[批次工单模型]
    B --> C{检测模式}
    C -->|测量| D[dim-measure 算法]
    C -->|缺陷检测| E[defect-detect OpenVINO]
    D --> F[归档+追溯]
    E --> F
    F --> G[异常处理/看门狗]
    G --> H[统一质量看板]
    H --> I[NG信号输出]
\`\`\`
```

对 dim-measure（相机→标定校正→透视变换→测量→判定→看板）和 defect-detect（上传→OpenVINO推理→看板）各画一张对应架构图。

### Step 2 · 全新 clone 验证

```bash
mkdir -p /tmp/verify_clone && cd /tmp/verify_clone
for repo in dim-measure defect-detect line-station; do
  git clone ~/lab/$repo $repo-test
  cd $repo-test
  poetry install
  poetry run pytest -q
  cd ..
done
```

记录任何失败的步骤，回到源仓库修复（常见问题：README 遗漏了某个系统依赖安装说明、`.gitignore` 误删了必需的空目录占位文件等）。

### Step 3 · 测试报告索引

每个仓库 README 补充：

```markdown
## 测试报告
- [重复性误差分析](docs/reports/repeatability_report.md)
- [客户POC测试报告](docs/reports/customer_test_report_xxx.md)
```

### Step 4 · 提交（三仓库）

```bash
for repo in dim-measure defect-detect line-station; do
  cd ~/lab/$repo
  git add -A
  git commit -m "docs(week45): unified README structure, mermaid architecture diagrams, report indexing"
  git push
  cd ~/lab
done
rm -rf /tmp/verify_clone
```
