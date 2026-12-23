---
name: go-concurrency
description: Use when writing concurrent Go: goroutines, channels, context cancellation, errgroup, sync primitives, worker pools, rate limiting, race detection and goroutine leaks.
---
# Go concurrency

## Principles
- Every goroutine has an **owner** that knows when it ends and how it is stopped. If you cannot say how it exits, it is a leak. Go 1.26 added an experimental goroutine leak profile (planned on by default in 1.27; check the release notes); use it on suspect services.
- Share memory by communicating, but a mutex is fine for protecting a small struct. Pick the simpler one.
- Start with sequential code; add concurrency only for measured I/O or CPU parallelism.

## Patterns
```go
g, ctx := errgroup.WithContext(ctx)
g.SetLimit(8)                       // bound concurrency
for _, u := range urls {
    g.Go(func() error { return fetch(ctx, u) })   // Go 1.22+: loop var is per-iteration
}
if err := g.Wait(); err != nil { return err }
```
- `errgroup` (golang.org/x/sync) for fan-out with first-error cancellation; `sync.WaitGroup` (with `wg.Go` where available in your toolchain) for fire-and-wait without errors.
- **Worker pool**: N goroutines reading from a jobs channel; the producer closes the channel; workers `range` it; results via a channel or slice indexed by job.
- **Pipelines**: each stage takes `ctx` and an input channel, returns an output channel, closes it when done, and selects on `ctx.Done()` when sending.
- **Timeouts/cancel**: `ctx, cancel := context.WithTimeout(parent, d); defer cancel()`. Check `ctx.Err()` in loops; pass `ctx` to every blocking call.
- **Rate limiting**: `golang.org/x/time/rate`; backoff with jitter on retries; always cap retries.

## Channels
- The **sender** closes, never the receiver; never close twice; closing is optional unless receivers `range`.
- Unbuffered = synchronization; buffered = decoupling with a bound. A buffer size is a design decision, justify it.
- `select` with `default` for non-blocking, with `ctx.Done()` to abort. A nil channel blocks forever (useful to disable a case).
- Do not send on a channel from a goroutine with no receiver guarantee: use a buffered channel of 1 or select on ctx.

## sync
- `sync.Mutex`/`RWMutex`: lock, `defer Unlock`, keep critical sections tiny, never call out to unknown code while locked, never copy a locked mutex (embed or pointer).
- `sync.Once`/`OnceFunc`/`OnceValue` for lazy init; `sync.Pool` only for measured allocation hot spots; `atomic.Int64` etc. for counters; `singleflight` to collapse duplicate calls.
- Avoid `sync.Map` unless the access pattern fits (many reads, disjoint keys).

## Testing
- Always `go test -race`. Use `testing/synctest` for deterministic time-based concurrent tests.
- No `time.Sleep` to wait for goroutines; use channels, `WaitGroup`, or synctest.
- Test shutdown: cancel the context and assert all goroutines return.

## Common bugs
Capturing loop variables in old Go (<1.22) · forgetting `cancel()` · sending to a closed channel · goroutine blocked on a channel nobody reads · data race on a map · holding a lock across a network call · unbounded goroutine creation per request.
