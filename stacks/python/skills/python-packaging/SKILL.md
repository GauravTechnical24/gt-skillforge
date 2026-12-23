---
name: python-packaging
description: Use when creating, packaging or publishing a Python project: uv, pyproject.toml, dependency groups, lockfiles, ruff and type-checker config, build backends, versions and CI.
---
# Python packaging and tooling

## Project setup with uv
```bash
uv init --package mylib        # src layout + pyproject.toml
uv add httpx                   # runtime dependency
uv add --dev pytest ruff mypy  # dev group
uv sync                        # create/update .venv from uv.lock
uv run pytest                  # run inside the env
uv lock --upgrade-package httpx
```
Commit `uv.lock` for applications. For libraries also commit it for reproducible CI, but keep dependency ranges wide in `pyproject.toml`.

## pyproject.toml skeleton
```toml
[project]
name = "mylib"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = ["httpx>=0.27"]

[dependency-groups]
dev = ["pytest", "ruff", "mypy"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.ruff]
line-length = 100
[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP", "SIM", "S", "RUF"]
```
Use ranges in libraries (`>=x,<next-major`), exact pins only via the lockfile. Pick a build backend (hatchling, setuptools, uv_build) and keep it.

## Tooling
- **ruff** does lint + format (`ruff check --fix`, `ruff format`). Replace flake8/isort/black.
- **Type checker**: mypy or pyright in strict-ish mode for `src/`; add types gradually with per-module overrides, not a global ignore.
- **pre-commit** or CI runs: ruff, type check, pytest, `uv lock --check`.
- Supply chain: install from a lockfile in CI (`uv sync --locked`), review new deps, use `pip-audit` or `uv pip audit` style checks, prefer well-maintained packages.

## Publishing
1. `uv build` (sdist + wheel). 2. Test install in a clean venv. 3. Publish with trusted publishing (OIDC) from CI, not a long-lived token. 4. Tag the release. Ask before publishing anything.

## Compatibility
- Support the versions your users need; drop EOL versions on a schedule and say so in the changelog.
- Test a matrix of oldest and newest supported Python in CI.
- Do not edit `sys.path` or use `pip install` into the global interpreter; one venv per project.
