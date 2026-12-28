# Node.js streams, async I/O, fetch and event-loop discipline
Read when: moving large data (files, HTTP bodies, DB exports), handling backpressure, calling outbound HTTP, scheduling work, or finding what blocks the event loop.
Targets: Node 22/24/26 LTS (26 is the current LTS line; Undici 8 bundled per the release notes: verify). `node:stream/promises`, Web Streams, `fetch`, `AbortSignal`.

## Choose the primitive
| Task | Use |
|---|---|
| Small file (< ~10 MB) | `fs.promises.readFile/writeFile` |
| Large file, transform, pipe to HTTP | `stream.pipeline` (promise version) |
| Line-by-line | `readline.createInterface({ input })` with `for await` |
| Outbound HTTP | global `fetch` (Undici) or `undici` directly for pools/agents |
| Many concurrent tasks | bounded pool (`p-limit`/own semaphore), not unbounded `Promise.all` |
| CPU-bound work | worker threads/child processes/queue (see worker threads reference) |
| Timers | `node:timers/promises` (`setTimeout(ms, undefined, { signal })`) |

## pipeline: the only safe way to connect streams
```js
import { pipeline } from "node:stream/promises";
import { createReadStream, createWriteStream } from "node:fs";
import { createGzip } from "node:zlib";

await pipeline(createReadStream(src), createGzip(), createWriteStream(`${src}.gz`), { signal });   // cleans up all streams on error/abort
```
Never `a.pipe(b)` without error handling on every stream (leaks descriptors). `pipeline` propagates errors, destroys streams, honours `AbortSignal`.
Async generators as transforms:
```js
async function* parseNdjson(source) {
  let buf = "";
  for await (const chunk of source) {
    buf += chunk;
    let i;
    while ((i = buf.indexOf("\n")) >= 0) { const line = buf.slice(0, i); buf = buf.slice(i + 1); if (line) yield JSON.parse(line); }
  }
  if (buf) yield JSON.parse(buf);
}
await pipeline(req, async function* (src) { for await (const row of parseNdjson(src)) yield JSON.stringify(await enrich(row)) + "\n"; }, res);
```

## Backpressure
`write()` returns `false` when the buffer is full: wait for `"drain"`. `pipeline`/`for await`/`stream.Readable.from` handle it. Don't accumulate whole bodies into arrays/strings unless bounded. Set `highWaterMark` only with measurements. Object-mode streams count objects, not bytes.

## Web Streams interop
`Readable.toWeb(nodeStream)`, `Readable.fromWeb(webStream)`, `Response.body` is a Web ReadableStream (`Readable.fromWeb(res.body)` to pipe to Node streams). `fetch` request streaming bodies need `duplex: "half"`.

## HTTP server streaming and limits
```js
import http from "node:http";
const server = http.createServer(async (req, res) => {
  try {
    res.setHeader("content-type", "application/x-ndjson");
    await pipeline(db.stream("select * from events"), toNdjson, res);
  } catch (err) { if (!res.headersSent) res.statusCode = 500; res.destroy(err); }
});
server.headersTimeout = 20_000; server.requestTimeout = 30_000; server.keepAliveTimeout = 5_000; server.maxRequestsPerSocket = 1000;
server.listen(3000);
```
Cap request body sizes (framework option or count bytes in a Transform and destroy with `413`). Handle client aborts: `req.on("close")`/`AbortSignal` from `res`/`req` (`req.signal` in some frameworks).

## Outbound HTTP robustness
```js
const res = await fetch(url, { signal: AbortSignal.timeout(5000), headers: { accept: "application/json" } });
if (!res.ok) throw new UpstreamError(res.status, await res.text().catch(() => ""));
```
Timeouts on every call (`AbortSignal.timeout`), retries with jitter only for idempotent requests, circuit breaker for flaky dependencies (`opossum`), reuse connections (Undici `Agent` with `connections`, `pipelining`, `keepAliveTimeout`), set `User-Agent`, limit response size when reading (`res.body` stream with a counter), validate JSON. Use `undici.setGlobalDispatcher(new Agent({ ... }))` to tune the global fetch pool (verify API for your Undici version). Corporate proxies: `NODE_USE_ENV_PROXY=1`/`HTTP_PROXY` support in recent Node (verify for your version) or `undici` `ProxyAgent`.

## Event loop discipline
| Blocker | Fix |
|---|---|
| `fs.*Sync`, `crypto.*Sync`, `zlib.*Sync` on hot paths | async versions |
| Big `JSON.parse/stringify` (> ~1 MB) | stream (`stream-json`), paginate, move to worker |
| Regex with catastrophic backtracking | rewrite, cap input length, `re2` |
| Tight loops over large arrays | chunk with `setImmediate`/`scheduler.yield()` (verify availability in Node) or worker |
| Sync password hashing | `crypto.scrypt` async / `argon2` async |
Measure: `perf_hooks.monitorEventLoopDelay({ resolution: 20 })` (alert if p99 > 100 ms), `--cpu-prof`, clinic.js/0x flamegraphs, `process.hrtime.bigint()` around suspects.

## AbortSignal everywhere
Create a root `AbortController` per request/job; pass `signal` into `fetch`, `fs.promises.*` (supports `signal`), `timers/promises`, `pipeline`, `events.once(emitter, "x", { signal })`, child processes (`spawn(..., { signal })`). On shutdown abort in-flight work.

## Events and errors
`EventEmitter` `error` events without listeners crash the process: always attach. Use `events.once`/`on` (async iterators) for event-to-promise. Increase listener limit only after understanding leaks (`MaxListenersExceededWarning` = leak). Remove listeners on teardown (use `{ signal }` option).

## File system tips
`fs.promises.open` + `filehandle.close()` in `finally`; `fs.cp`, `fs.rm({ recursive, force })`, `fs.mkdtemp` for temp dirs (clean in `finally`); atomic writes: write temp file in same dir then `rename`; use `path.resolve` + prefix check against traversal (`resolved.startsWith(root + path.sep)`); watch with `fs.watch` carefully (platform differences) or `chokidar`.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Memory spikes serving files | `readFile` into memory | stream with `pipeline` |
| "write after end"/ERR_STREAM_PREMATURE_CLOSE | client aborted, no handling | `pipeline` with error handling; ignore premature close for aborts |
| Process exits silently mid-stream | missing `await`/uncaught stream error | await `pipeline`, listen for `error` |
| Latency spikes under load | blocking sync call | profile event loop delay |
| Sockets exhausted | new connection per request | shared Undici agent, close bodies (`await res.body?.cancel()` when not reading) |
| Unread fetch body leaks | response not consumed | consume or cancel |
| Hanging requests | no timeout | `AbortSignal.timeout` |

## Checklist
- [ ] `pipeline` for stream chains; bounded buffers; body size limits
- [ ] Timeouts + abort propagation on every outbound call and job
- [ ] No sync I/O or heavy CPU on request paths; event-loop delay monitored
- [ ] Response bodies always consumed or cancelled; shared HTTP agent tuned
