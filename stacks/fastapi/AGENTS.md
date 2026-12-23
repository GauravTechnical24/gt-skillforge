# AGENTS.md (FastAPI)
Stack: FastAPI 0.16x · Pydantic v2 · SQLAlchemy 2 (async) · Alembic · uvicorn
Commands: `uv run fastapi dev` · `ruff check .` · `pytest -q` · `alembic upgrade head`
Rules: Pydantic models for every request/response (`response_model`); dependencies via `Depends`; no blocking calls in `async def`; settings via pydantic-settings; auth in dependencies, never only in the client; pin `fastapi` (pre-1.0, minors can break).
Skills to use: fastapi-core, fastapi-data, fastapi-ops.
