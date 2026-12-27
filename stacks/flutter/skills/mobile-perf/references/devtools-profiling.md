# Profiling Flutter apps (DevTools, traces, CI metrics)

Read when: starting a performance investigation, reading a frame timeline, capturing traces on a device, or adding perf regression checks.
Targets: Flutter 3.50 DevTools, profile mode. Sources: docs.flutter.dev/perf, docs.flutter.dev/tools/devtools (verify UI labels, they move between releases).

## Method

1. Real mid-range device (not flagship, not emulator), `flutter run --profile` (release-like AOT, tracing on). Debug mode is 5-10x slower and misleading.
2. Record baseline: scenario, device, OS, mode, numbers.
3. Change one variable, repeat 3 runs, report median.
4. Keep a before/after table in the PR.

## Budgets

| Refresh | UI + raster budget per frame |
|---|---|
| 60 Hz | 16.6 ms (aim ≤ 12 ms each thread) |
| 90 Hz / 120 Hz | 11 ms / 8.3 ms |
Jank = frame over budget. Check both threads separately: **UI thread** (Dart: build/layout/paint) and **raster thread** (GPU commands). Slow UI ⇒ your Dart/widget work. Slow raster ⇒ expensive painting (saveLayer, blur, clip, huge images, shaders).

## DevTools panels

| Panel | Use |
|---|---|
| Performance → Frame analysis | red frames, "Frame Analysis" hints; filter to janky frames; Flutter frames chart UI vs raster |
| Performance → Timeline events | zoom a slow frame: `Build`, `Layout`, `Paint`; enable "Track widget builds/layouts/paints" for per-widget rebuild cost (adds overhead) |
| CPU Profiler | record during scroll; bottom-up for self time, flame chart for call stacks; look for JSON, regex, sync IO, sort |
| Memory | allocations, snapshot diff, GC events; see memory reference |
| Inspector | widget tree; "Highlight repaints" (repaint rainbow), "Highlight oversized images", "Show performance overlay" |
| Network | request timing, payload size, duplicates |
| App size | analyze `*-code-size-analysis_*.json` |
| Logging | `dart:developer` `log`, GC, framework events |

Open: `dart devtools` or from IDE; attach with `flutter attach` for a running profile build.

## Custom timeline spans

```dart
import 'dart:developer';
Timeline.timeSync('parse_catalog', () => parse(raw));       // appears in DevTools timeline
final flow = Flow.begin(); Timeline.startSync('sync', flow: flow); ... Timeline.finishSync();
```
Add spans around startup phases, parsing, DB queries; they cost almost nothing in profile builds. Remove noisy ones before release (they are compiled out in release only if guarded; verify).

## Programmatic frame stats

```dart
SchedulerBinding.instance.addTimingsCallback((timings) {
  for (final t in timings) {
    if (t.totalSpan > const Duration(milliseconds: 32)) log.warn('slow frame ${t.totalSpan.inMilliseconds}ms build=${t.buildDuration} raster=${t.rasterDuration}');
  }
});
```
Ship as sampled telemetry (1-5 % users) to your observability backend: slow frame rate (% >16 ms, >700 ms frozen) is the field metric. Firebase Performance and Sentry offer frame tracking (verify per SDK).

## Perf tests in CI

```dart
final binding = IntegrationTestWidgetsFlutterBinding.ensureInitialized();
testWidgets('feed scroll', (t) async {
  await app.main(); await t.pumpAndSettle();
  await binding.traceAction(() async {
    await t.fling(find.byType(ListView), const Offset(0, -2000), 3000);
    await t.pumpAndSettle();
  }, reportKey: 'feed_scroll');
});
```
Driver writes `build/feed_scroll.timeline_summary.json` (`average_frame_build_time_millis`, `90th_percentile_frame_rasterizer_time_millis`, `missed_frame_build_budget_count`): compare to a stored baseline with a tolerance (e.g. +15 %). Run on a pinned physical device or device-farm model, since emulators vary. Android: Macrobenchmark with `FrameTimingMetric`, `StartupTimingMetric`; iOS: `XCTApplicationLaunchMetric` and `xctrace` (see the native references).

## Platform tools

| Platform | Tool |
|---|---|
| Android | Perfetto / `adb shell dumpsys gfxinfo <pkg> framestats`, Android Studio Profiler, Macrobenchmark + Baseline Profiles (benefit Dart? no: only for Android/Kotlin code, engine start) |
| iOS | Instruments: Time Profiler, Allocations, Leaks, Hangs, Metal System Trace |
| Both | `flutter run --profile --trace-skia`/Impeller tracing flags (verify current) |

## Reading a slow frame: decision table

| Evidence | Cause | Next |
|---|---|---|
| Build > 8 ms | too much rebuilt or heavy `build` | rebuilds reference |
| Layout > 8 ms | intrinsic sizing, nested `shrinkWrap`, `IntrinsicHeight`, huge `Wrap` | replace with fixed extents/slivers |
| Paint small, raster huge | `saveLayer` (Opacity, ShaderMask, ClipRRect with antiAliasWithSaveLayer, BackdropFilter), big images | shader/Impeller reference |
| Periodic long frames | GC | reduce allocations in build/animations |
| First run only slow | shader/pipeline compile or asset decode | Impeller precompiles; warm up images |
| Spike on navigation | route builds heavy page synchronously | defer, skeleton, `RepaintBoundary` |

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Numbers worse with DevTools attached | tracking widget builds | disable tracking when measuring totals |
| Fast in profile on emulator, slow on device | emulator GPU/CPU | measure on device |
| Results vary 30 % run to run | thermal throttling, background load | cool-down, airplane mode, 3-run median |
| Cannot find hot code | obfuscated/stripped symbols | profile without `--obfuscate` or symbolicate |

## Checklist

- [ ] Profile mode, physical mid-range device, baseline recorded
- [ ] UI vs raster thread identified before fixing
- [ ] Before/after numbers in PR; perf test or field metric guards the fix
