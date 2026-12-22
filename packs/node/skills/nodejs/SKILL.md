---
name: nodejs
description: Use for Node.js services and tooling: LTS choice, ESM, config, async/streams, error handling, logging, graceful shutdown, dependency hygiene.
---

# Node.js

- **Runtime (checked 2026-12-22):** Node 26 is the current LTS line for new projects (LTS since 2026-10-28, EOL 2029-04-30); Node 24 is in maintenance from Oct 2026 (EOL 2028-04-30); Node 22 maintenance ends 2027-04-30; Node 20 is EOL. From Node 27, one major per year and every major becomes LTS. Pin in `.nvmrc`/`engines`/CI. Details: `references/versions.md`.
- ESM (`"type": "module"`); built-ins via `node:` specifiers; `fetch`, `AbortController`, `node:test`, `--watch`, `--env-file` are built in. TypeScript: build with `tsc`/`tsx`/bundler per project (Node can strip types in recent versions: check the Node docs for the flag state on your version).
- **Config:** read env once at startup into a validated object (schema); fail fast on missing vars; never log it; `.env` never committed; `.env.example` with placeholders.
- **Async:** never block the event loop (no sync fs/crypto/regex-heavy work on hot paths; use workers/queues); streams with `pipeline` for large payloads; set timeouts on every outbound call.
- **Errors:** one central error handler; operational vs programmer errors; handle `unhandledRejection`/`uncaughtException` by logging and exiting (let the supervisor restart).
- **Logging:** structured JSON (pino), request ids, levels; redact tokens/PII.
- **Shutdown:** on `SIGTERM` stop accepting connections, drain in-flight requests, close DB pools, then exit within the platform's grace period.
- **Security/hygiene:** `npm ci` in CI, lockfile committed, `npm audit`, minimal dependencies, no `postinstall` surprises (review new packages' scripts), run as non-root in containers, `NODE_ENV=production`.
- **Health:** `/healthz` (liveness) and `/readyz` (dependencies) endpoints.
