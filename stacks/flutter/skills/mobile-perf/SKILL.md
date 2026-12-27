---
name: mobile-perf
description: Use for jank, slow startup, memory, battery, app size, list or image performance: measure first, fix the bottleneck, re-measure.
---

# Performance

Never optimize without a measurement. Record baseline, change one thing, measure again.

## Measure

- Always **profile mode on a real device** (`flutter run --profile`); debug mode numbers are meaningless.
- Flutter DevTools: Performance (frame budget 16.6 ms at 60 Hz, 8.3 ms at 120 Hz), CPU, Memory, App size (`flutter build apk --analyze-size`).
- Android: Macrobenchmark + Baseline Profiles, Perfetto, Android Studio Profiler. iOS: Instruments (Time Profiler, Allocations, Hangs).
- Startup: time to first frame and to interactive. Track in CI if critical.

## Fix, by symptom

| Symptom | Typical fix |
|---|---|
| Jank in lists | `ListView.builder`/`LazyColumn`/`List` lazy; stable keys; `itemExtent`; avoid heavy item builds; paginate |
| Excess rebuilds | `const`, split widgets, narrow `ref.watch` with `select`, move state down, `RepaintBoundary` only after measuring |
| Shader/first-frame jank | Impeller is default on current Flutter; verify with trace before any workaround |
| Heavy compute on UI thread | `Isolate.run` / `compute`, `Dispatchers.Default`, Swift actors/detached tasks |
| Images | Right-size decode (`cacheWidth`/`cacheHeight`, Coil/Glide sizing, downsampling), cache, WebP/AVIF |
| Memory leaks | Dispose controllers, cancel streams and timers, no static references to contexts, check listeners |
| Startup | Defer non-critical init, lazy providers, avoid blocking `main()`, trim plugins |
| Size | `--split-debug-info`, `--obfuscate`, tree-shake icons, remove unused assets/packages, App Bundle |
| Battery/network | Batch requests, backoff, honor Doze/WorkManager constraints, avoid polling |

## Rules

- Do not add caching, isolates or `RepaintBoundary` speculatively.
- Report before/after numbers with device and mode. If you could not measure, say "not measured".

## References

| File | Read when |
|---|---|
| `references/devtools-profiling.md` | starting an investigation, reading frame timelines, perf tests in CI |
| `references/rebuilds-lists-images.md` | rebuilds, list/grid jank, image decode, layout and animation cost |
| `references/impeller-shader-jank.md` | raster-thread cost, Impeller flags, custom shaders, saveLayer |
| `references/memory-startup-size.md` | leaks, cold start, app size analysis, battery and network |
