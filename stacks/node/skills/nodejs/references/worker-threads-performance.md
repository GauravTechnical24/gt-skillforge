# Worker threads, clustering and performance profiling in Node.js
Read when: offloading CPU-bound work, scaling across cores, sharing memory between threads, profiling CPU/memory, or diagnosing leaks and latency.
Targets: Node 22/24/26 LTS. Profiling flag stability from nodejs.org/api/cli (`--cpu-prof` flags stable since v22.4/v20.16); others verify.

## Parallelism decision table
| Need | Use |
|---|---|
| CPU-heavy function inside a service (image resize, crypto, parsing, compression) | `worker_threads` pool (Piscina) |
| Scale a stateless HTTP service over cores | multiple processes/containers (orchestrator) or `node:cluster`; prefer containers |
| Run untrusted/foreign binaries | `child_process.spawn` with limits (not shell) |
| Long jobs, retries, schedules | queue (BullMQ/pg-boss/SQS) with worker processes |
| I/O concurrency | event loop; no workers needed |
Workers don't speed up I/O-bound code. One worker per CPU core at most; keep the main thread for I/O.

## Worker pool (Piscina)
```js
// pool.js
import Piscina from "piscina";
export const pool = new Piscina({ filename: new URL("./resize.worker.js", import.meta.url).href, maxThreads: Math.max(1, os.availableParallelism() - 1), idleTimeout: 30_000 });
// caller
const out = await pool.run({ buf, width: 800 }, { transferList: [buf.buffer], signal });   // transfer ArrayBuffer, no copy
// resize.worker.js
export default async function ({ buf, width }) { return await sharpResize(buf, width); }
```
Raw API: `new Worker(url, { workerData, resourceLimits: { maxOldGenerationSizeMb: 256 } })`, `parentPort.postMessage`, `worker.terminate()`. Handle `error` and `exit` events. Messages use structured clone (no functions/classes); transfer `ArrayBuffer`s; share memory with `SharedArrayBuffer` + `Atomics` only when necessary.
Worker startup costs tens of ms: use a pool; warm on boot; cap queue length (`maxQueue`) and shed load with 503.
TypeScript workers: point to compiled JS, or run with type stripping (Node 26 strips types by default; `.ts` extension in the URL) or `tsx` loader in dev (verify worker support in your setup).

## cluster / multi-process
`node:cluster` forks workers sharing a port: acceptable on VMs; in Kubernetes prefer one process per container and scale replicas. Keep sessions/caches out of process memory. Graceful rolling restarts: stop accepting, drain, exit.

## Child processes
```js
import { spawn } from "node:child_process";
const p = spawn("ffmpeg", ["-i", input, "-t", "10", out], { stdio: ["ignore", "pipe", "pipe"], signal, timeout: 60_000 });   // args array: never interpolate user input into a shell string
```
Avoid `exec` with user data; set `cwd`, `env` allowlist, timeouts, output limits; use `execFile`/`spawn`.

## Profiling workflow
1. **Reproduce under load** (autocannon/k6) with production-like data and `NODE_ENV=production`.
2. **CPU**: `node --cpu-prof --cpu-prof-dir=./prof server.js` -> open `.cpuprofile` in Chrome DevTools/Speedscope; or `node --inspect` + DevTools Profiler; flamegraphs via `0x`/`clinic flame`. Look for wide frames on your code, JSON, regex, crypto, logging.
2b. Event loop: `monitorEventLoopDelay`; clinic doctor.
3. **Memory**: `--heapsnapshot-signal=SIGUSR2` then `kill -USR2 <pid>` (compare two snapshots in DevTools: retained size growth), `--heap-prof`, `process.memoryUsage()`/`v8.getHeapStatistics()` metrics; `--max-old-space-size` below container memory (~75%).
4. **Fatal diagnostics**: `--report-on-fatalerror --report-on-signal` write diagnostic reports (JSON) with `--diagnostic-dir`; `process.report.writeReport()` programmatically.
5. Fix the top frame, re-measure; keep profiles with the PR.

## Common performance wins
| Area | Action |
|---|---|
| Logging | async structured logger (pino), no `console.log` in hot paths, lower level in prod |
| JSON | avoid re-serializing; `fast-json-stringify` for stable schemas; paginate |
| DB | pooling, prepared statements, batch queries, indexes (see database skills), avoid N+1 |
| HTTP | keep-alive agents, compression at proxy, HTTP caching headers, `ETag` |
| Crypto | async APIs, offload bcrypt/argon2 to libuv pool (default size 4: `UV_THREADPOOL_SIZE` up to ~16 for heavy fs/crypto/dns) |
| DNS | `dns.lookup` uses the threadpool; cache or use `c-ares` resolver (`dns.resolve`) for high volume |
| Startup | lazy import heavy modules, snapshot (`node --snapshot-blob`, verify), SEA code cache |
| GC | fewer allocations in hot loops; reuse buffers; avoid huge object graphs; `--max-semi-space-size` tuning only with data |

## Memory leak hunting
Typical sources: unbounded caches/Maps (use LRU with max), event listeners added per request, closures retaining requests, global arrays of promises, timers not cleared, streams not destroyed. Process: monitor RSS/heapUsed growth after load stops -> snapshot A, run load, snapshot B -> "Comparison" view sorted by delta -> trace retainers.

## Benchmarks
`autocannon -c 100 -d 30 http://localhost:3000/path`; micro: `mitata`/`tinybench`; always warm up, run multiple iterations, compare before/after in same environment; beware optimizing without a profile.

## Observability hooks
`perf_hooks.performance.timerify/measure`, `PerformanceObserver` for GC (`entryTypes: ["gc"]`) and HTTP; `AsyncLocalStorage` for request context (cheap in modern Node); metrics via prom-client/OTel.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Worker pool slower than inline | tiny tasks/serialization cost | batch work; transfer buffers; keep inline for < ~1 ms tasks |
| Main thread still blocked | heavy work before dispatch (e.g. parsing) | move parsing into worker |
| OOM kills in container | heap limit above cgroup limit | set `--max-old-space-size` ~75% of limit |
| Cluster workers lose in-memory sessions | per-process state | external store |
| High p99 only under load | threadpool saturation | `UV_THREADPOOL_SIZE`, offload |
| Profiles dominated by dev tooling | non-production mode | `NODE_ENV=production`, no `--inspect` overhead |

## Checklist
- [ ] CPU work off the main thread via a bounded pool; queue limit with load shedding
- [ ] Event-loop delay and heap metrics exported; profiles saved with perf PRs
- [ ] Heap limit below container limit; leak procedure documented
- [ ] No shell interpolation in child processes; timeouts set
