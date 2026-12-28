# Node.js service foundations: config, errors, shutdown, structure
Read when: starting or hardening a Node service: project layout, environment/config handling, error taxonomy, process-level handlers, graceful shutdown, health endpoints, ESM details.
Targets: Node 22/24/26 LTS, ESM. `--env-file` is stable-ish (no longer experimental in 22.21/24.10: verify), type stripping is stable and on by default in Node 26 (verified at nodejs.org/api/typescript).

## Layout
```
src/
  main.ts            # entry: load config, build deps, start server, register shutdown
  config.ts          # validated env -> typed object
  app.ts             # builds the HTTP app/handlers (no listen)
  server.ts          # listen + graceful shutdown helpers
  modules/orders/{routes,service,repo,schema}.ts
  lib/{logger,errors,http,db}.ts
test/
```
Layers: transport (HTTP) -> service (business rules) -> repository (DB). Dependencies injected from `main.ts` (no hidden singletons) so tests can swap them. Keep `app` creation separate from `listen`.

## Running TypeScript
| Option | Notes |
|---|---|
| Node type stripping (`node src/main.ts`) | stable and default in Node 26; erasable syntax only (no `enum`, runtime `namespace`, parameter properties); `--experimental-transform-types` removed in 26; ignores tsconfig (`paths` unsupported: use `#` subpath imports); requires explicit `.ts` extensions in imports; no stripping under `node_modules` |
| `tsx` | dev runner supporting tsconfig paths and more syntax |
| `tsc` build to `dist/` | production artifact, no runtime TS dependency; also the type-check step (`tsc --noEmit`) |
Always type-check separately (`tsc --noEmit`): stripping doesn't check types. Recommended tsconfig for strip-friendly code: `erasableSyntaxOnly`, `verbatimModuleSyntax`, `module: nodenext`, `rewriteRelativeImportExtensions`.

## Configuration
```ts
// config.ts
import { z } from "zod";
const Schema = z.object({
  NODE_ENV: z.enum(["development", "test", "production"]).default("development"),
  PORT: z.coerce.number().int().min(1).max(65535).default(3000),
  DATABASE_URL: z.url(),
  LOG_LEVEL: z.enum(["trace", "debug", "info", "warn", "error"]).default("info"),
  SHUTDOWN_TIMEOUT_MS: z.coerce.number().int().default(25_000),
});
export type Config = z.infer<typeof Schema>;
export function loadConfig(env = process.env): Config {
  const r = Schema.safeParse(env);
  if (!r.success) { console.error("Invalid configuration:", z.flattenError(r.error).fieldErrors); process.exit(1); }   // names only, never values
  return Object.freeze(r.data);
}
```
- 12-factor: config from env; secrets from the platform/secret manager (files mounted at `/run/secrets`, read at startup), not committed. `.env.example` placeholders.
- Local dev: `node --env-file=.env src/main.ts` or `--env-file-if-exists`; `process.loadEnvFile()`/`util.parseEnv` exist (verify stability); don't load `.env` in production images.
- Parse once at startup; pass config down; never read `process.env` deep in business code.
- Feature flags via config or a flag service; defaults safe.

## Error taxonomy
| Kind | Examples | Handling |
|---|---|---|
| Operational | invalid input, not found, upstream timeout, DB down | map to status/codes, retry where safe, log at warn/error |
| Programmer | TypeError, broken invariant | log, fail the request (500); for uncaught -> exit |
```ts
export class AppError extends Error {
  constructor(message: string, readonly code: string, readonly status = 500, opts?: { cause?: unknown; expose?: boolean }) {
    super(message, { cause: opts?.cause }); this.name = new.target.name; this.expose = opts?.expose ?? status < 500;
  }
  readonly expose: boolean;
}
export class NotFound extends AppError { constructor(what: string) { super(`${what} not found`, "NOT_FOUND", 404); } }
```
One central error handler converts `AppError` into the API error shape and everything else into a generic 500 with request id; log the `cause` chain.

## Process-level safety net
```ts
process.on("unhandledRejection", (reason) => { logger.fatal({ err: reason }, "unhandledRejection"); shutdown("unhandledRejection", 1); });
process.on("uncaughtException", (err) => { logger.fatal({ err }, "uncaughtException"); shutdown("uncaughtException", 1); });
process.on("warning", (w) => logger.warn({ warning: w }, "node warning"));
```
After an uncaught exception state is undefined: log, attempt a quick graceful close with a hard timeout, exit non-zero; the supervisor restarts. Node already exits on unhandled rejections (default `--unhandled-rejections=throw`).

## Graceful shutdown
```ts
let closing = false;
async function shutdown(signal: string, code = 0) {
  if (closing) return; closing = true;
  logger.info({ signal }, "shutting down");
  const timer = setTimeout(() => { logger.error("shutdown timed out"); process.exit(1); }, config.SHUTDOWN_TIMEOUT_MS); timer.unref();
  try {
    readiness.set(false);                         // /readyz now fails so the LB stops routing
    await new Promise<void>((res, rej) => server.close((e) => (e ? rej(e) : res())));      // stop accepting, finish in-flight
    server.closeIdleConnections?.();              // Node 19+: drop idle keep-alive sockets
    await queue.close(); await db.end();          // reverse order of startup
    process.exit(code);
  } catch (e) { logger.error({ err: e }, "shutdown failed"); process.exit(1); }
}
for (const s of ["SIGTERM", "SIGINT"] as const) process.on(s, () => void shutdown(s));
```
Align `SHUTDOWN_TIMEOUT_MS` with the platform grace period (Kubernetes default 30 s) and add a `preStop` sleep (5-10 s) so endpoints deregister before closing. Abort long-running jobs via a root `AbortController`. `server.closeAllConnections()` after the timeout for stragglers.

## Health endpoints
`GET /healthz` liveness (process responsive: no dependency checks), `GET /readyz` readiness (DB/cache reachable within a short timeout, not shutting down), `GET /startupz` optional. No auth, tiny responses, excluded from request logs/rate limits.

## Modules and imports
`"type": "module"`; `node:` specifiers; `import.meta.dirname/filename` (Node 20.11+); JSON imports `with { type: "json" }`; subpath imports `"imports": { "#lib/*": "./src/lib/*.ts" }` (works at runtime without bundlers); top-level await only in entry modules; `exports` for packages. Pin runtime with `.nvmrc`/`engines` (`">=24"` or `"26"`), `packageManager` field.

## Dependencies
Prefer built-ins (`fetch`, `node:test`, `parseArgs`, `AbortSignal`, `crypto.randomUUID`, `structuredClone`, `util.styleText`); few, vetted dependencies; commit lockfile; `npm ci`; `npm audit`; renovate.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Requests dropped on deploy | exits immediately on SIGTERM | drain + readiness flip + preStop |
| Process hangs on shutdown | open keep-alive sockets/handles | `closeIdleConnections`, close pools, timeout + exit |
| Secrets in logs | logged config object | log keys only; redact |
| Crash loop on bad env | validation at first use | validate at boot; fail fast with clear message |
| Cannot find module `./x` | missing extension in ESM | add `.js`/`.ts` extension |
| `ERR_UNSUPPORTED_TYPESCRIPT_SYNTAX` | enum/namespace/parameter properties | replace with erasable constructs |
| Type errors unnoticed | relying on stripping | `tsc --noEmit` in CI |

## Checklist
- [ ] Config validated at boot, typed, frozen; secrets not in repo/logs
- [ ] Central error handling; unhandled errors log + exit
- [ ] SIGTERM drains, readiness flips, timeout < platform grace period
- [ ] Liveness/readiness endpoints; engines/.nvmrc pinned
- [ ] Type-check step independent of runtime stripping
