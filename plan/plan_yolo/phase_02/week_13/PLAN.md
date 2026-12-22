# Week 13 PLAN · 标定理论 + 棋盘格准备（Phase02 · 第4月 · 第1周）

## 0. 本周只做一件事

吃透针孔相机模型的数学原理（内参/外参/畸变系数分别是什么、解决什么问题），打印一张标定板，新建项目1仓库骨架。

不碰：实际标定拍摄和 `cv2.calibrateCamera` 调用（Week14）；畸变校正（Week15）。本周只看懂原理、准备好工具，不跑标定算法。

## 1. 资产锚点

- 项目1【工业零件尺寸测量系统】的理论地基（phase_02 week_13 README）。
- 本周之后多出来的东西：`~/lab/dim-measure` 新仓库（复用 phase_01 脚手架结构）+ 打印好的棋盘格标定板（实物）+ `docs/notes/week13.md` 标定原理笔记。

## 2. 起点（前置确认）

```bash
cd ~/lab
ls vision-lab   # phase_01 脚手架应该还在，作为模板参考
python3 --version && poetry --version
```

## 3. 验收清单

- [ ] `~/lab/dim-measure` 已 `git init`，复用 `vision-lab` 的 `pyproject.toml`/日志/配置模块结构（`poetry install` 一次成功）
- [ ] 打印 1 张 9×6（或类似规格）棋盘格标定板，贴在硬质平板上，确认打印无明显形变（用直尺量方格边长，误差 <1mm）
- [ ] 能用自己的话写清楚（`docs/notes/week13.md`，每项 2-3 句）：
  - 内参矩阵（焦距 fx/fy、主点 cx/cy）代表什么
  - 外参（旋转+平移）代表什么
  - 径向畸变（k1,k2,k3）和切向畸变（p1,p2）分别导致图像什么样的形变
- [ ] 画一张（手绘或文字版）针孔成像模型示意图，标出世界坐标系→相机坐标系→图像坐标系的转换链路
- [ ] 已提交并推送

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 60min | P0 | 新建 dim-measure 仓库骨架（复用脚手架） |
| 工作日晚 ×1 | 90min | P0 | 针孔相机模型原理学习 + 笔记 |
| 工作日晚 ×1 | 60min | P0 | 内参/外参/畸变系数逐项理解 + 笔记 |
| 周末 ×1 | 45min | P0 | 下载打印棋盘格、裁剪贴板、量尺寸确认 |
| 周末 ×1 | 45min | P1 | 整理笔记 + 推送 |

时间不足时最低保留：原理笔记（内参/外参/畸变系数能说清楚）+ 打印好标定板，仓库骨架可以放到 Week14 开头顺带建。

## 5. 本周学习要点

- 针孔相机模型：世界坐标点 → （外参：旋转R+平移t）→ 相机坐标系 → （内参矩阵K：fx,fy,cx,cy）→ 图像平面像素坐标。这条链路是后续「从像素反推物理尺寸」的数学基础。
- 内参矩阵 K 只和相机/镜头本身有关（固定不变，除非换镜头/变焦），外参则每次相机摆放位置变了就要重新求。
- 畸变分两种：径向畸变（镜头中心到边缘成像比例变化，表现为「桶形」或「枕形」扭曲，用 k1,k2,k3 建模）、切向畸变（镜头和成像平面不完全平行导致，用 p1,p2 建模，通常比径向畸变小得多）。
- 重投影误差（后续 Week14 会用到）：用求出的内外参把已知三维点投影回图像，和实际检测到的像素位置比较，误差越小标定越准。
- 资料：https://docs.opencv.org/4.x/dc/dbb/tutorial_py_calibration.html 、https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html

## 6. 执行步骤

### Step 1 · 新建仓库骨架

```bash
cd ~/lab
mkdir dim-measure && cd dim-measure
git init
cp ../vision-lab/pyproject.toml .
poetry install
mkdir -p src/dimmeasure configs logs data/calib_shots docs/notes tests
touch src/dimmeasure/__init__.py
# 复用 Week01 的 logging_setup.py / config.py，路径里的模块名改成 dimmeasure
cp ../vision-lab/src/visionlab/logging_setup.py src/dimmeasure/logging_setup.py
cp ../vision-lab/src/visionlab/config.py src/dimmeasure/config.py
sed -i '' 's/visionlab/dimmeasure/g' src/dimmeasure/*.py 2>/dev/null || true
```

### Step 2 · 打印棋盘格

从 OpenCV 官方或在线工具生成 9×6 内角点棋盘格 PDF（方格边长建议 20-25mm，便于家用打印机 A4 打印），打印后用直尺量 5 个方格的总长度，换算单格边长，确认和设计尺寸误差 <1mm（打印机缩放问题很常见，必须实测）。贴到硬纸板/亚克力板上保持平整。

### Step 3 · 原理学习 + 笔记

阅读 OpenCV 标定教程前半部分（不跑代码，只看原理），完成 `docs/notes/week13.md`：

```markdown
# Week13 标定原理笔记

## 针孔相机模型链路
世界坐标 (X,Y,Z) --[R,t 外参]--> 相机坐标 --[K 内参]--> 图像像素坐标 (u,v)

## 内参矩阵 K
fx, fy: 焦距（像素单位），cx, cy: 主点坐标（通常接近图像中心）。
含义：决定了相机坐标系下的三维点如何投影成像素坐标，只和相机/镜头有关。

## 外参 [R|t]
旋转矩阵R + 平移向量t，描述相机在世界坐标系中的位置和朝向；每次移动相机/工件都要重新求。

## 畸变系数
径向畸变 k1,k2,k3：镜头边缘和中心成像比例不同，表现为桶形/枕形扭曲。
切向畸变 p1,p2：镜头与成像平面不完全平行导致，通常数值很小。
```

### Step 4 · 提交

```bash
cd ~/lab/dim-measure
git add -A
git commit -m "feat(week13): project1 scaffold + calibration theory notes + printed checkerboard"
git remote add origin <your-repo-url>
git push -u origin main
```
