---
name: python-core
description: Use when writing or reviewing Python 3.14/3.15 code: typing, dataclasses, errors, async, pathlib, logging, project layout, lazy imports and free-threading caveats.
---
# Python core

## Defaults
- Target the project's declared version (`requires-python`). New code: 3.14 or 3.15. Check `python --version` before using new syntax.
- Type-hint every public function and return value. Use built-in generics (`list[str]`, `dict[str, int]`), `X | None`, `type` aliases, `Self`, `Protocol` for structural interfaces, `TypedDict`/`dataclass(slots=True, frozen=True)` for data.
- Annotations are evaluated lazily since 3.14 (PEP 649): forward references work without quotes. Do not rely on `from __future__ import annotations` in new code unless the project already does.
- `pathlib.Path` for paths, `with` for resources, `logging` for output (never `print` in libraries), `enum` instead of magic strings, f-strings for formatting.

## Errors
- Raise specific exceptions; define a small hierarchy per package. Never bare `except:`; catch the narrowest type and keep the `try` body tiny.
- Chain with `raise X(...) from err`. Do not swallow exceptions silently. Use `ExceptionGroup` and `except*` only with `asyncio.TaskGroup`.
- Validate at boundaries (input, files, network); trust internal types.

## Data and structure
- Prefer functions plus small dataclasses over deep class hierarchies. Composition over inheritance.
- No mutable default args; use `None` or `field(default_factory=...)`.
- Use `collections.abc` types for parameters (`Sequence`, `Mapping`, `Iterable`), concrete types for returns.
- Comprehensions and generators for simple transforms; a loop when logic is non-trivial.
- 3.15: `frozendict` and `sentinel` built-ins exist and UTF-8 is the default encoding; still pass `encoding=` explicitly for portable code.

## Async
- `asyncio.run` at the entry point; `asyncio.TaskGroup` for concurrent work (structured; cancels siblings on error); `asyncio.timeout()` for deadlines.
- Never call blocking code in `async def`: use `asyncio.to_thread` or an async library. Never `time.sleep` in a coroutine.
- Always await or hold a reference to created tasks.

## Performance
- Measure first (`python -X importtime`, `cProfile`, the 3.15 sampling profiler Tachyon). Fix algorithms before micro-tuning.
- 3.15 explicit lazy imports (PEP 810; see What's New in 3.15 for the syntax) cut startup for CLIs; use only if the project targets 3.15+.
- Free-threaded builds (3.14+ supported): do not assume the GIL protects shared mutable state; use locks, queues or immutable data. Check C-extension support first.

## Layout
```
pyproject.toml      # metadata, deps, tool config (ruff, pytest, mypy)
src/<pkg>/          # importable code (src layout)
tests/
```
No `setup.py`/`requirements.txt` for new projects. No wildcard imports. No work at import time.

## Done
`ruff check`, `ruff format --check`, type checker, `pytest` all clean. See `references/versions.md` for dated version facts.
