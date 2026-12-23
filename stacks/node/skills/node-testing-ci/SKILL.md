---
name: node-testing-ci
description: Use when testing Node.js services and setting up CI: node:test or Vitest, supertest, mocking, coverage, TypeScript execution, Docker images, health checks and supply-chain checks.
---
# Node testing and CI

## Test runner
Use the repo's (Vitest, Jest or the built-in `node:test`). For new small services `node --test` has no dependencies:
```js
import { test } from "node:test";
import assert from "node:assert/strict";

test("parses ids", async (t) => {
  await t.test("rejects empty", () => assert.throws(() => parseId(""), /empty/));
});
```
Run: `node --test`, `node --test --experimental-test-coverage` (check your Node version for coverage flags), or `npx vitest run`. Node 22+ can run TypeScript with type stripping in simple cases (check `node --version` and flags), but still type-check with `tsc --noEmit`.

## What to test
- Pure logic: unit tests, no I/O. HTTP: start the app on an ephemeral port or use `supertest`/`fetch` against `app.listen(0)`; assert status, headers and body shape; test 400/401/403/404/409/500 paths.
- Data: real database in a container (Testcontainers) or a disposable local one; run migrations; reset per test file. Do not mock the database driver and call it an integration test.
- External HTTP: `nock`/MSW/undici `MockAgent`; never hit real services in tests.
- Time/randomness: fake timers (`t.mock.timers`, `vi.useFakeTimers`), inject clocks/ID generators.
- Errors: unhandled rejections fail the run (`--unhandled-rejections=strict` is the default in modern Node); assert rejected promises (`await assert.rejects(...)`).
- Concurrency: tests are independent and parallel-safe; no shared ports or files (use `0` ports and temp dirs).

## Quality gate
```
npm ci
npm run lint            # eslint
npx tsc --noEmit        # if TypeScript
npm test -- --coverage
npm audit --omit=dev    # and a lockfile review for new deps
```
Pin the Node version (`engines`, `.nvmrc`/`.node-version`, CI matrix of supported LTS lines). Commit the lockfile; use `npm ci`, never `npm install`, in CI. Consider `--ignore-scripts` for installs in untrusted contexts and review postinstall scripts of new packages; enable provenance when publishing packages.

## Docker
```dockerfile
FROM node:26-slim AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build && npm prune --omit=dev
FROM node:26-slim
ENV NODE_ENV=production
WORKDIR /app
COPY --from=build /app/node_modules ./node_modules
COPY --from=build /app/dist ./dist
USER node
CMD ["node", "dist/server.js"]
```
Pin tags (ideally digests), non-root, no secrets in layers, `.dockerignore` for `node_modules`, `.env`, `.git`. Handle `SIGTERM` for graceful shutdown (close server, drain connections, close DB).

## Runtime checks
Health (`/healthz`) and readiness (`/readyz`) endpoints; structured logs; metrics/traces (OpenTelemetry); memory limits (`--max-old-space-size` below the container limit); unhandled rejection/uncaught exception handlers log and exit so the orchestrator restarts.

## Done
Tests deterministic and isolated · lint/type/test/audit green in CI on the supported Node versions · image builds and starts with only production deps.
