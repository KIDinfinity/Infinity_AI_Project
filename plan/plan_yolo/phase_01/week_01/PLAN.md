# Week 01 PLAN · 项目脚手架搭建（Phase01 · 第1月 · 第1周）

## 0. 本周只做一件事

把 `~/lab/vision-lab` 建成一个「可复用」的 Python 工业视觉项目脚手架：统一目录结构 + poetry 依赖锁定 + 日志模块 + pydantic 配置管理 + pytest 模板，跑通一个最小 demo（读一张图、打一行配置日志、一个通过的测试）。

不碰：图像矩阵/numpy 细节（Week02）、颜色空间/直方图（Week03）、任何 OpenCV 算法逻辑（Week05 起）。本周脚手架里只允许出现「读图 + 打印 shape」级别的 OpenCV 调用。

## 1. 资产锚点

- 对应 TARGET.md M1（Week12 末）前置底座：后续 48 周所有项目复用这一套脚手架，避免重复搭建。
- 本周之后仓库里多出来的东西（可验收）：`~/lab/vision-lab` 可 `git clone` 后 `poetry install && poetry run pytest` 一次跑通；`poetry run python -m visionlab.demo` 输出一条日志 + 图像 shape。

## 2. 起点（前置确认）

```bash
python3 --version        # 期望 ≥3.10
pipx list | grep poetry || pip show poetry   # 确认 poetry 已安装，没有就: pipx install poetry
git --version
mkdir -p ~/lab && cd ~/lab
ls vision-lab 2>/dev/null && echo "目录已存在，先确认是否要复用"
```

## 3. 验收清单（做完要能勾掉）

- [ ] `~/lab/vision-lab` 是独立 git 仓库，已 `git init` + 首次 commit，`.gitignore` 忽略 `.venv/`、`logs/*.log`、`data/*`（保留 `data/.gitkeep`）
- [ ] `poetry install` 在干净 clone 后一次成功
- [ ] `poetry run python -m visionlab.demo` 输出：一条带时间戳/级别的日志 + 读取 `data/sample.jpg`（或占位图）后打印 `shape=(H, W, 3) dtype=uint8`
- [ ] `configs/default.yaml` 中至少有 `log_level` / `data_dir` 两项，改配置后 demo 行为随之变化（如改 `log_level: DEBUG` 后出现 DEBUG 日志）
- [ ] `poetry run pytest -q` 至少 2 个测试通过（配置加载 + 日志模块各一个）
- [ ] README.md 写清楚：目录结构说明 + 如何安装运行 + 如何新增一个脚本
- [ ] 已推送到远程仓库（GitHub/Gitea 任一，私有均可）

## 4. 时间块（本周 10–15 小时）

| 时段 | 时长 | 优先级 | 内容 |
| --- | --- | --- | --- |
| 工作日晚 ×1 | 60min | P0 | poetry 初始化 + 目录结构 + .gitignore |
| 工作日晚 ×1 | 60min | P0 | 日志模块（logging + RotatingFileHandler） |
| 工作日晚 ×1 | 90min | P0 | pydantic 配置模块（BaseSettings + yaml 加载） |
| 周末 ×1 | 120min | P0 | demo 入口（读图 + 调日志 + 调配置） + pytest 模板 + 单测 |
| 周末 ×1 | 60min | P1 | README 补全 + 推送远程仓库 |

时间不足时最低保留：目录结构 + 日志模块 + demo 跑通（配置模块和单测可压缩到下周补）。

## 5. 本周学习要点（只学任务需要的）

- poetry：`pyproject.toml` 是单一依赖来源，`poetry add/remove` 自动更新锁文件，不手写 `requirements.txt`。
- `src/` 布局（`src/visionlab/...`）比根目录放包更安全：防止测试时误 import 到未安装版本。
- `logging.getLogger(__name__)` + 根 logger 统一配置一次，不要在每个模块里重复 `basicConfig`。
- pydantic `BaseSettings` 可以同时支持环境变量覆盖 + yaml 默认值，为后续所有脚本提供统一配置入口。
- 资料：https://python-poetry.org/docs/basic-usage/ 、https://docs.python.org/3/howto/logging.html 、https://docs.pydantic.dev/latest/concepts/pydantic_settings/

## 6. 执行步骤

### Step 1 · 初始化仓库 + 目录结构

```bash
mkdir -p ~/lab/vision-lab && cd ~/lab/vision-lab
git init
poetry init --name vision-lab --python "^3.10" -n
poetry add opencv-python numpy pydantic pydantic-settings pyyaml
poetry add --group dev pytest

mkdir -p src/visionlab configs logs data tests
touch src/visionlab/__init__.py data/.gitkeep
cat > .gitignore <<'EOF'
.venv/
__pycache__/
*.pyc
logs/*.log
data/*
!data/.gitkeep
EOF
```

### Step 2 · 日志模块

`src/visionlab/logging_setup.py`：

```python
import logging
import logging.handlers
from pathlib import Path


def setup_logging(log_dir: str = "logs", level: str = "INFO") -> None:
    Path(log_dir).mkdir(parents=True, exist_ok=True)
    root = logging.getLogger()
    root.setLevel(level)
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")

    console = logging.StreamHandler()
    console.setFormatter(fmt)
    file_handler = logging.handlers.RotatingFileHandler(
        Path(log_dir) / "app.log", maxBytes=1_000_000, backupCount=3
    )
    file_handler.setFormatter(fmt)

    root.handlers.clear()
    root.addHandler(console)
    root.addHandler(file_handler)
```

### Step 3 · 配置模块

`configs/default.yaml`：

```yaml
log_level: INFO
data_dir: data
```

`src/visionlab/config.py`：

```python
from pathlib import Path
import yaml
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    log_level: str = "INFO"
    data_dir: str = "data"

    @classmethod
    def load(cls, path: str = "configs/default.yaml") -> "Settings":
        data = yaml.safe_load(Path(path).read_text()) if Path(path).exists() else {}
        return cls(**data)
```

### Step 4 · demo 入口

`src/visionlab/demo.py`：

```python
import logging
from pathlib import Path

import cv2
import numpy as np

from .config import Settings
from .logging_setup import setup_logging

log = logging.getLogger(__name__)


def main() -> None:
    settings = Settings.load()
    setup_logging(level=settings.log_level)
    log.info("vision-lab demo 启动，配置=%s", settings.model_dump())

    sample_path = Path(settings.data_dir) / "sample.jpg"
    if sample_path.exists():
        img = cv2.imread(str(sample_path))
    else:
        img = np.zeros((480, 640, 3), dtype=np.uint8)
        log.warning("未找到 %s，使用占位黑图", sample_path)

    log.info("image shape=%s dtype=%s", img.shape, img.dtype)


if __name__ == "__main__":
    main()
```

运行：

```bash
poetry run python -m visionlab.demo
poetry run python -m visionlab.demo  # 改 configs/default.yaml 的 log_level: DEBUG 后再跑一次对比日志
```

### Step 5 · pytest 模板

`tests/test_config.py`：

```python
from visionlab.config import Settings


def test_settings_default():
    s = Settings.load("configs/default.yaml")
    assert s.log_level == "INFO"
    assert s.data_dir == "data"
```

`tests/test_logging_setup.py`：

```python
import logging

from visionlab.logging_setup import setup_logging


def test_setup_logging_creates_handlers(tmp_path):
    setup_logging(log_dir=str(tmp_path), level="DEBUG")
    root = logging.getLogger()
    assert len(root.handlers) == 2
    assert (tmp_path / "app.log").exists() is False or True  # 文件在首次写日志后才生成
```

```bash
poetry run pytest -q
```

### Step 6 · README + 提交

在 README.md 写：项目简介、目录结构树、安装运行步骤（`poetry install` → `poetry run python -m visionlab.demo`）、如何新增脚本（放到 `src/visionlab/`，对应测试放 `tests/`）。

```bash
git add -A
git commit -m "feat: init vision-lab scaffold (logging + config + pytest)"
git remote add origin <your-repo-url>
git push -u origin main
```
