---
name: django-security-deploy
description: Use when hardening or deploying Django: check --deploy, settings, secrets, HTTPS, CSRF/CORS, static and media files, gunicorn/uvicorn, Docker, migrations in CI/CD and monitoring.
---
# Django security and deployment

## Security settings (production)
```python
DEBUG = False
ALLOWED_HOSTS = ["example.com"]
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000   # raise gradually
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
CSRF_TRUSTED_ORIGINS = ["https://example.com"]
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")  # only behind a proxy that sets it
```
Run `python manage.py check --deploy` and fix every warning (or document why not).

## Checklist
- `SECRET_KEY` and DB credentials from the environment/secret manager; rotate if leaked. `.env` is git-ignored.
- Password validators on; `argon2` hasher (`django[argon2]`) preferred.
- ORM or parameterized SQL only; `raw()`/`extra()` with params, never string formatting.
- Templates autoescape; sanitize user HTML (bleach/nh3) if you must render it.
- File uploads: validate type and size, store outside the web root or on object storage, random filenames, serve via signed URLs.
- CORS: `django-cors-headers` with an explicit origin list. CSRF stays on for cookie auth.
- Rate-limit login and password reset. Log auth failures. Keep admin URL behind VPN/SSO or 2FA.
- Update Django to the latest patch (security releases land often); run `pip-audit` in CI.

## Static and media
`collectstatic` in the build; serve static with WhiteNoise or a CDN/web server; media on object storage (`django-storages`). Never serve user uploads from the same origin without content-type checks.

## Process model
- WSGI: `gunicorn config.wsgi --workers N --timeout 30`. ASGI: `gunicorn -k uvicorn_worker.UvicornWorker config.asgi` or uvicorn. Reverse proxy (nginx/Caddy/cloud LB) terminates TLS.
- Run migrations as a separate release step, once per deploy, not on every container start.
- Health endpoint checks DB and cache. Graceful shutdown on SIGTERM.

## Docker sketch
Multi-stage; `python:<version>-slim`; non-root user; `collectstatic` at build; no secrets baked in; pinned lockfile install.

## CI/CD order
lint -> type check -> `makemigrations --check` -> tests -> `check --deploy` -> build image -> run migrations -> roll out -> smoke test. Ask before any production migration that drops or rewrites data.

## Monitoring
Error tracking (Sentry or similar), structured logs without PII or tokens, slow query log, uptime check, alert on 5xx and queue depth.
