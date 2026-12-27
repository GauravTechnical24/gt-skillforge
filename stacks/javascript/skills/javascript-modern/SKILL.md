---
name: javascript-modern
description: Use for JavaScript code quality: ES modules and CJS interop, async/await and cancellation, error handling, immutable data, Temporal dates, money, iterators, common pitfalls.
---

# Modern JavaScript

## Quick rules
- ES modules everywhere (`"type": "module"`, extensions in relative imports, `node:` for built-ins); named exports; no import-time side effects.
- `const` by default, no `var`, `===` only; `?.` and `??` over `||` for defaults.
- Every promise is awaited, returned or caught; no `forEach(async ...)`; independent work via `Promise.all`/`allSettled`; bound concurrency for batches.
- Every network call has a timeout and a signal: `AbortSignal.timeout()`, `AbortSignal.any()`, pass `signal` through layers; latest-wins UIs abort the previous request.
- Retry only idempotent/transient failures, with exponential backoff and jitter; honour `Retry-After`.
- Throw `Error` subclasses with a stable `code` and `{ cause }`; catch at boundaries; never swallow; log once with the cause chain; no secrets in logs.
- Parse untrusted JSON in try/catch then validate with a schema; never recursive-merge untrusted objects (prototype pollution).
- Don't mutate arguments or shared state: `toSorted`, `toSpliced`, `with`, `structuredClone`, `Object.groupBy`, `Map`/`Set` for keyed data.
- Time: UTC ISO-8601 on the wire; `Temporal` where supported (Node 26 enables it by default; verify browser support or use a polyfill); no ms-arithmetic across DST.
- Money: integer minor units + currency code; `Intl.NumberFormat` for display; `BigInt` for IDs beyond 2^53.
- Never `eval`/`new Function`; never build HTML from strings with untrusted data; dynamic `import()` paths from allowlists only.
- Prefer platform APIs (`fetch`, `URL`, `FormData`, `structuredClone`, `Intl`) over dependencies; check MDN/Baseline before using new syntax and mark browser-support assumptions.
- Tooling and publishing: see js-tooling; DOM/browser APIs: see js-browser-apis; tests: see web-testing.

## Decision table
| Need | Choose |
|---|---|
| Several independent awaits | `Promise.all` |
| Want all outcomes | `Promise.allSettled` |
| Many items, limited downstream | pool with `limit` |
| Huge/infinite sequence | generator or iterator helpers (verify support) |
| Expected failure in pure logic | `{ ok, value/error }` result |
| Unexpected failure | throw `Error` with `cause` |

## References
| File | Read when |
|---|---|
| `references/async-concurrency.md` | parallelism, cancellation, timeouts, retries, async iteration, races, unhandled rejections |
| `references/errors-iterators-data.md` | error classes, JSON parsing, collections, generators, Temporal, money, Intl |
| `references/modules-esm-interop.md` | CJS to ESM, `exports` maps, dynamic import, import maps, circular imports |
