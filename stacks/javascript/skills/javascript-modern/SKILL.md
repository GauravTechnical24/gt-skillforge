---
name: javascript-modern
description: Use for JavaScript code quality: ES modules, async patterns, error handling, immutability, Node/browser APIs, Temporal, common pitfalls.
---

# Modern JavaScript

- ES modules everywhere (`import`/`export`, `"type": "module"`); `const` by default; no `var`; strict equality; optional chaining and nullish coalescing over `||` for defaults.
- Async: `async/await`; run independent work with `Promise.all`/`allSettled`; never leave a promise unhandled (`await` or `.catch`); cancel with `AbortController` (fetch, timers, streams); add timeouts to network calls.
- Errors: throw `Error` subclasses with `cause`; do not swallow; return typed results at module boundaries where useful.
- Data: prefer immutable updates, `structuredClone` for deep copies, `Array.prototype.toSorted/toSpliced/with`, `Object.groupBy`, `Map`/`Set` for keyed data; JSON-parse untrusted input inside try/catch and validate shape.
- Dates: use `Temporal` where available (enabled by default in Node 26; check browser support and polyfill needs); store timestamps in UTC ISO-8601.
- Avoid: mutating arguments, `==`, floating-point money (use integer minor units), `eval`/`new Function`, building HTML from strings, unbounded `JSON.stringify` of large objects in hot paths.
- Tooling: ESLint flat config + Prettier (or the project's formatter); tests with Vitest/Jest/`node:test`.
- Browser: `fetch`, `URL`, `FormData`, `IntersectionObserver`, `dialog`, `structuredClone`; check MDN for support.
