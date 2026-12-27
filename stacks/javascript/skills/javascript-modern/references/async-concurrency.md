# Async, concurrency, cancellation and timeouts
Read when: writing promise code, parallelising work, adding timeouts/retries/cancellation, async iteration, or debugging unhandled rejections and race conditions.
Targets: ES2025 and Node 22/24/26 + evergreen browsers. `Promise.try`, `Array.fromAsync`, `Promise.withResolvers`: check your runtime targets (verify).

## Pattern table
| Need | Code |
|---|---|
| Independent calls, fail fast | `await Promise.all([a(), b()])` |
| Independent, want every outcome | `await Promise.allSettled(ps)` |
| First success | `await Promise.any(ps)` (AggregateError if all fail) |
| Race with timeout | `AbortSignal.timeout(ms)` passed to the API |
| Limit concurrency | small pool (below) or `p-limit` |
| Sequential | `for (const x of xs) await f(x)` |
| Deferred handle | `const { promise, resolve, reject } = Promise.withResolvers()` |
| Sync-or-async function to promise | `Promise.try(() => fn())` (verify support) |
| Collect async iterable | `await Array.fromAsync(iter)` (verify support) |

Never `xs.forEach(async ...)` (not awaited) or `await` inside `.map` without `Promise.all`.

## Cancellation and timeouts
```js
async function getJson(url, { signal, timeoutMs = 5000 } = {}) {
  const s = signal ? AbortSignal.any([signal, AbortSignal.timeout(timeoutMs)]) : AbortSignal.timeout(timeoutMs);
  const res = await fetch(url, { signal: s });
  if (!res.ok) throw new HttpError(res.status, url);
  return res.json();
}
// caller
const ctrl = new AbortController();
button.addEventListener("click", () => ctrl.abort(new Error("user cancelled")));
```
- `AbortSignal.timeout()` throws `TimeoutError` (DOMException), manual abort throws `AbortError` or your reason: check `signal.reason`/`err.name`.
- Pass `signal` through every layer; listen with `signal.addEventListener("abort", ..., { once: true })`; use `signal.throwIfAborted()` in loops.
- Latest-wins UI (typeahead): abort the previous controller before starting a new request.
- `addEventListener(type, fn, { signal })` removes listeners on abort: no manual cleanup.

## Bounded concurrency
```js
async function mapLimit(items, limit, fn) {
  const results = new Array(items.length);
  let next = 0;
  async function worker() {
    for (let i = next++; i < items.length; i = next++) results[i] = await fn(items[i], i);
  }
  await Promise.all(Array.from({ length: Math.min(limit, items.length) }, worker));
  return results;
}
```
Use for batch API calls and file work; choose limit from downstream capacity (5-20 typical).

## Retries with backoff (idempotent calls only)
```js
async function retry(fn, { tries = 4, base = 200, signal } = {}) {
  for (let i = 0; ; i++) {
    try { return await fn(); }
    catch (e) {
      if (i >= tries - 1 || !isTransient(e) || signal?.aborted) throw e;
      const delay = Math.random() * base * 2 ** i;          // full jitter
      await new Promise((r) => setTimeout(r, delay));
    }
  }
}
```
Retry on network errors, 408/429/502/503/504; honour `Retry-After`; never retry non-idempotent POST without an idempotency key.

## Async iteration and streams
```js
async function* pages(url) {
  for (let next = url; next; ) {
    const r = await (await fetch(next)).json();
    yield* r.items;
    next = r.next;
  }
}
for await (const item of pages("/api/items")) { if (done(item)) break; }   // break calls iterator.return() -> cleanup
```
Web Streams: `res.body.pipeThrough(new TextDecoderStream())`; `ReadableStream` is async iterable in modern runtimes (verify browsers). Backpressure: consumers pull, so don't buffer unboundedly.

## Ordering and races
- Promise callbacks are microtasks: they run before timers/IO. A tight `await`-loop with no IO can starve the event loop.
- Guard against stale responses: tag requests with a counter or abort previous ones.
- Read-modify-write across awaits is not atomic: serialize with a queue/mutex (promise chain) or do it in the database.
```js
let tail = Promise.resolve();
const serial = (fn) => (tail = tail.then(fn, fn));
```
- Debounce user input (leading/trailing as needed); throttle scroll/resize; prefer `requestAnimationFrame` for visual work, `scheduler.yield()`/`postTask` to chunk work (verify support).

## Unhandled rejections
Every promise is awaited, returned, or has `.catch`. Node exits on unhandled rejections by default; browsers log them. Fire-and-forget must still catch: `void task().catch(log)`. Add `window.addEventListener("unhandledrejection", report)` / `process.on("unhandledRejection", ...)` for telemetry only.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Work finishes after function returned | `forEach(async)` | `for...of` or `Promise.all(map)` |
| Total time = sum of calls | awaiting sequentially | `Promise.all` |
| One failure hides other results | `Promise.all` rejects early | `allSettled` |
| Request never ends | no timeout | `AbortSignal.timeout` |
| Stale data renders | out-of-order responses | abort previous / ignore stale |
| Timer keeps process alive | pending `setTimeout` | `timer.unref()` (Node) or clear on abort |
| `await` in constructor | impossible | static async factory |

## Checklist
- [ ] Every network call has timeout + signal
- [ ] Parallelism bounded; failures handled deliberately
- [ ] No floating promises; no `forEach(async)`
- [ ] Retries only for idempotent/transient failures with jitter
