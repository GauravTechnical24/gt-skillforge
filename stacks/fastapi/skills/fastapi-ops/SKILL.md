---
name: fastapi-ops
description: Use when testing, securing or deploying a FastAPI service: TestClient/httpx, auth, CORS, rate limits, uvicorn/gunicorn, Docker, health checks, logging and observability.
---
# FastAPI testing, security, deployment

## Testing
- Sync tests: `TestClient(app)`. Async tests: `httpx.AsyncClient(transport=ASGITransport(app=app), base_url="http://test")` with `pytest-asyncio`/`anyio`.
- Override dependencies (`app.dependency_overrides`) for auth and DB; clear after each test.
- Test: happy path, validation failure (422), auth missing (401), forbidden (403), not found (404), conflict (409). Assert response body shape, not just status.
- Lifespan runs with `with TestClient(app)` or an async lifespan manager; use it so startup bugs surface.

## Security
- Passwords: `argon2`/`bcrypt` via a maintained library (`pwdlib`, `passlib`); never store plain or fast hashes.
- JWT: validate signature, `exp`, `aud`, `iss`; short-lived access tokens; rotate refresh tokens; keep secrets in env/secret manager.
- Authorize every route that touches user data; test one user cannot read another's resource.
- CORS: explicit origin list. Trusted hosts middleware in prod. Limit body size at the proxy.
- Rate limit auth and expensive routes (proxy or `slowapi`/Redis).
- Disable docs in prod only if they expose internals you do not want public (`docs_url=None`), but do not rely on that as security.
- Dependency audit in CI (`pip-audit`); no `eval`, no shelling out with user input.

## Running
- Dev: `fastapi dev` (reload). Prod: `fastapi run`, or `uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers N`, or gunicorn with uvicorn workers. Behind a reverse proxy set forwarded-header trust explicitly (`--forwarded-allow-ips` to the proxy only).
- Workers = about CPU cores for CPU-light I/O services; do not multiply DB pools blindly (pool size x workers <= DB limit).

## Docker sketch
```dockerfile
FROM python:3.14-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev
COPY app ./app
USER 10001
CMD ["uv","run","fastapi","run","app/main.py","--port","8000"]
```
Pin image tags, run as non-root, no secrets in the image, healthcheck endpoint `GET /healthz` (liveness) and `/readyz` (DB reachable).

## Observability
Structured JSON logs with request id; metrics (Prometheus/OpenTelemetry); never log tokens, passwords or full request bodies; alert on 5xx rate and latency.
