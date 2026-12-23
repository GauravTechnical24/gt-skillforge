---
name: python-testing
description: Use when writing or fixing Python tests: pytest fixtures, parametrization, mocking, property tests with Hypothesis, async tests, coverage and flaky-test handling.
---
# Python testing (pytest)

## Shape
- `tests/` mirrors `src/<pkg>/`. Files `test_*.py`, functions `test_<behavior>_<condition>`. One behavior per test; Arrange / Act / Assert.
- Test behavior through public interfaces. Do not assert on private attributes or call counts unless the call is the behavior.
- Cover success, failure, edge (empty, None, boundary) and one realistic integration path.

## Tools
- **Fixtures** in `conftest.py` for shared setup; scope narrowly (`function` default). Use `yield` fixtures for teardown, `tmp_path` for files, `monkeypatch` for env/attrs, `caplog`/`capsys` for output.
- **Parametrize** instead of loops: `@pytest.mark.parametrize("raw,expected", [...], ids=[...])`.
- **Mocking**: `unittest.mock` / `pytest-mock`; patch where the name is *used*, not defined. Prefer fakes (in-memory repo) over deep mocks. Use `autospec=True` so signatures are checked.
- **Property tests**: Hypothesis for parsers, serializers, invariants (round-trip, idempotence). Keep strategies small and deterministic with `@settings(derandomize=True)` in CI.
- **Async**: `pytest-asyncio` (set `asyncio_mode = "auto"` in config) or `anyio`; never run your own event loop inside a test.
- **Time and randomness**: inject a clock or use `freezegun`/`time-machine`; seed RNGs.
- **Exceptions**: `with pytest.raises(ValueError, match="...")`.

## Config (pyproject.toml)
```toml
[tool.pytest.ini_options]
addopts = "-ra -q --strict-markers --strict-config"
testpaths = ["tests"]
markers = ["integration: needs external services"]
```
Coverage: `pytest --cov=<pkg> --cov-report=term-missing --cov-fail-under=<project floor>`. Do not chase 100%; cover logic and error paths.

## Rules
- Tests must not touch the network, real clocks, or shared global state. Mark slow/integration tests and run them separately.
- A flaky test is a bug: find the shared state or timing, do not add retries or `sleep`.
- Bug fix = failing test first, then the fix.
- Run the narrowest first: `pytest tests/path::test_name -x -q`, then the suite.
- Never edit a test to make it pass without saying why the expectation was wrong.
