# Repository Guidelines

## Project Structure & Module Organization
- Planned layout (create folders as they are implemented):
  - `collector/` — mitmproxy/CDP hooks, browser automation.
  - `env/` — Gym-compatible environment, featurizers, action masking.
  - `models/` — IL/RL training code and checkpoints.
  - `data/` — raw logs, processed datasets (no secrets).
  - `eval/` — offline metrics, plots, dashboards.
  - `configs/` — Hydra/pydantic configs; do not hardcode secrets.
  - `scripts/` — CLI utilities (e.g., `scripts/record.py`, `scripts/train.py`).
  - `tests/` — unit/integration tests.

## Build, Test, and Development Commands
- Create venv: `python3 -m venv .venv && source .venv/bin/activate`
- Install deps:
  - If `pyproject.toml`: `pip install -e .[dev]`
  - Else: `pip install -r requirements.txt -r requirements-dev.txt`
- Lint/format: `ruff check .` and `ruff format .` (or `black . && isort .`)
- Run tests: `pytest -q`
- Example script runs (once added): `python -m scripts.record` or `python -m scripts.train`

## Coding Style & Naming Conventions
- Python 3.10+; PEP 8; 4-space indent; type hints required.
- Naming: modules `lower_snake_case`, classes `PascalCase`, functions/vars `snake_case`, constants `UPPER_CASE`.
- Docstrings: Google-style; include input/output types and units.
- Keep files focused; prefer small, composable functions; avoid side effects in `__init__.py`.

## Testing Guidelines
- Framework: `pytest` with `tests/test_*.py` naming.
- Aim for ~80% coverage on core utils/featurizers; integration tests for env and collectors.
- Use fakes over network calls; record small fixtures under `tests/fixtures/`.
- Run `pytest -q` locally before opening a PR.

## Commit & Pull Request Guidelines
- Git history is minimal; adopt Conventional Commits:
  - `feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`, `ci:`
- Branches: `feature/<slug>` or `fix/<slug>`.
- PRs: include What/Why, screenshots or logs for automation flows, repro steps, and linked issues. Keep diffs small and focused.

## Security & Configuration Tips
- Do not commit API keys, cookies, or CA certs. Use `.env` and local config overrides (e.g., `configs/local.yaml`); gitignore them.
- Be mindful of game ToS and anti-cheat. Throttle automation, add jitter, and avoid high-risk accounts.
- Redact identifiers in logs and datasets; version feature extractors for reproducibility.

## Agent-Specific Instructions
- Keep changes minimal, follow the structure above, and update docs/tests alongside code. Prefer clear error messages and deterministic behavior.

---

# 仓库贡献指南（中文）

## 项目结构与模块组织
- 预期布局（按需逐步创建）：
  - `collector/` —— mitmproxy/CDP 钩子与浏览器自动化。
  - `env/` —— Gym 环境封装、特征化与动作掩码。
  - `models/` —— IL/RL 训练与检查点。
  - `data/` —— 原始日志与处理后的数据集（勿包含敏感信息）。
  - `eval/` —— 评估指标、图表与看板。
  - `configs/` —— 配置文件（勿硬编码秘钥）。
  - `scripts/` —— 实用脚本（如 `scripts/record.py`、`scripts/train.py`）。
  - `tests/` —— 单元/集成测试。

## 构建、测试与开发命令
- 创建虚拟环境：`python3 -m venv .venv && source .venv/bin/activate`
- 安装依赖：
  - 存在 `pyproject.toml`：`pip install -e .[dev]`
  - 否则：`pip install -r requirements.txt -r requirements-dev.txt`
- 代码质量：`ruff check .` 与 `ruff format .`（或 `black . && isort .`）
- 运行测试：`pytest -q`
- 示例脚本（加入后）：`python -m scripts.record` 或 `python -m scripts.train`

## 代码风格与命名规范
- Python 3.10+；PEP 8；4 空格缩进；必须使用类型标注。
- 命名：模块/函数/变量用 `snake_case`；类用 `PascalCase`；常量用 `UPPER_CASE`。
- 文档：Google 风格 docstring，说明入参/出参与单位。
- 保持单一职责；避免在 `__init__.py` 中产生副作用。

## 测试规范
- 测试框架：`pytest`；命名 `tests/test_*.py`。
- 覆盖率：核心工具/特征化模块建议 ≥80%；环境与采集建议做集成测试。
- 使用 fake/fixture 替代真实网络调用；放于 `tests/fixtures/`。
- 提交前本地执行 `pytest -q`。

## 提交与合并请求
- 采用 Conventional Commits：`feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`, `ci:`。
- 分支命名：`feature/<slug>` 或 `fix/<slug>`。
- PR 内容：说明 What/Why、自动化日志/截图、复现步骤与关联 Issue；保持变更聚焦。

## 安全与配置提示
- 禁止提交 API Key、Cookie、CA 证书等敏感信息。使用 `.env` 与本地覆盖配置（如 `configs/local.yaml`），并忽略提交。
- 注意游戏 ToS 与反作弊；节流自动化，增加抖动，避免高风险账号。
- 日志与数据需脱敏；特征提取逻辑需版本化以保证可复现性。

## 面向智能体的补充说明
- 变更尽量小步快跑；修改代码需同步更新文档与测试；错误信息清晰可诊断；行为尽量可确定。
