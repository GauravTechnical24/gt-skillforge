# AGENTS.md (Python)
Stack: Python 3.14/3.15 · uv · ruff · pytest · type hints checked by mypy or pyright
Commands: `uv sync` · `ruff check . && ruff format --check .` · `pytest -q` · `mypy .` (or pyright)
Rules: type-hint public functions; no mutable default args; `pathlib`, context managers, `logging` not `print`; specific exceptions, never bare `except`; dependencies only in `pyproject.toml`, locked.
Skills to use: python-core, python-testing, python-packaging.
