# Animation performance

Read when: an animation drops frames, scrolling janks during motion, or before shipping heavy motion (blur, shaders, large lists with effects).
Targets: Flutter 3.50 with Impeller default on iOS and Android 10+ (desktop default since 3.47; verify web). DevTools Performance view. Budgets: 16.6 ms @60 Hz, 8.3 ms @120 Hz for both UI and raster threads.

## Measure first

```
flutter run --profile -d <real device>          # never judge perf in debug or on emulator GPU
flutter run --profile --trace-skia              # (legacy) only if Skia backend; Impeller uses different tooling: verify
```
DevTools → Performance: enable "Track widget builds", "Track layouts", "Track paints"; look at frame chart:
| Slow thread | Meaning | Typical fixes |
|---|---|---|
| UI (build/layout) | too much Dart work per frame | smaller rebuild scope, `const`, `AnimatedBuilder.child`, avoid layout animation, move compute to isolate |
| Raster | GPU cost | cut `saveLayer`, blur, clip, huge images, many transparent layers |
| Both | animation drives full-tree rebuild | restructure |
Enable `showPerformanceOverlay` quickly. "Highlight repaints" (`debugRepaintRainbowEnabled`) shows what repaints per frame. `Timeline` events with `Timeline.startSync('x')` for custom traces.

## UI thread (Dart) tactics

| Do | Why |
|---|---|
| `AnimatedBuilder(child: static)` / `*Transition` | rebuild only animated leaf |
| Use `ValueListenableBuilder`/`ListenableBuilder` around the smallest widget | scope |
| `const` constructors and extracted widgets | skip rebuild |
| Avoid `setState` on parent in `addListener` | rebuilds whole subtree |
| Avoid layout-changing animations on large subtrees (`AnimatedContainer` width/height of big lists) | layout cost + relayout of children |
| Use `Transform`/`Opacity`-based motion | no relayout |
| Precompute paths/paints; `Paint` objects as fields in painters | allocations |
| `isolate` for JSON/image decode (`compute`/`Isolate.run`) | frame pacing |
| Key lists with stable keys | element reuse |

## Raster thread tactics

| Cost driver | Fix |
|---|---|
| `Opacity` widget over complex subtree | `FadeTransition` (no saveLayer when child single layer) or `AnimatedOpacity`; or bake into paint color alpha |
| `ClipRRect`/`ClipPath` with `Clip.antiAlias` on animated/large areas | `Clip.hardEdge` where acceptable, or decorate with `BoxDecoration(borderRadius)` |
| `BackdropFilter` (blur) | limit area, avoid animating, avoid in lists; test on low-end devices |
| Shadows (`BoxShadow` with large blur) on many items | fewer/cheaper (`elevation` small) or pre-render |
| Large images | decode at display size (`cacheWidth`/`cacheHeight`, `ResizeImage`), correct asset resolution |
| Many overlapping layers | `RepaintBoundary` around independently animating regions; not everywhere |
| Shader jank (first run compile) | Impeller precompiles shaders; for custom `FragmentProgram` (`ShaderMask`/`CustomPainter` shaders) load in `initState`/bootstrap (`FragmentProgram.fromAsset`) before use (verify) |

## RepaintBoundary

Add when: an animated/updating widget sits beside heavy static content (e.g. spinner over map, ticker in a list header), or a scroll item repaints frequently. Check with Highlight Repaints. Not free (extra layer memory); over-use hurts. `ListView` already wraps children (`addRepaintBoundaries: true`).

## Lists and scrolling + animation

- Use `ListView.builder`/slivers; avoid animating each item continuously.
- `AnimatedList` for insert/remove with `Duration` ≤250 ms; avoid animating >20 items at once.
- Parallax: use `Scrollable.of`/`ScrollController` + `Transform` in `AnimatedBuilder` per visible item only; or `SliverPersistentHeader` for collapsing headers.
- `cacheExtent` increases offscreen builds; keep default unless prefetching images.
- Preload images used in the next screen: `precacheImage(provider, context)`.

## Impeller notes

- Impeller is the default renderer on iOS (since 3.29) and Android 10+ (3.44); disable only for diagnosis: `--no-enable-impeller` (verify flag spelling) and report regressions.
- Android: Vulkan preferred, GLES fallback; some old devices fall back, so test oldest supported device.
- Blur and complex clips are cheaper than Skia in many cases but still verify.

## Reduced motion and battery

Honor `disableAnimations`; pause loops when app is backgrounded (`AppLifecycleListener(onHide:)`) and when route off-screen (`TickerMode` automatically stops tickers of hidden routes); avoid 120 Hz-forcing continuous animations in idle screens; a continuously animating widget keeps GPU busy (battery). `Ticker` mute when `!TickerMode.of(context)`.

## Regression guarding

- Integration test with `IntegrationTestWidgetsFlutterBinding.traceAction` + `TimelineSummary` on a profile build; assert `missed frame` counts and `90th_percentile_frame_build_time` thresholds in CI on a fixed device (Firebase Test Lab/Device farm).
```dart
await binding.traceAction(() async { await tester.fling(find.byType(ListView), const Offset(0, -500), 3000); await tester.pumpAndSettle(); }, reportKey: 'scroll_timeline');
```
- Track startup/first-frame times as well (see perf skill for app-level profiling).

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Smooth in debug emulator, jank on device | measured in debug/emulator | profile on device |
| Spinner causes whole page repaint | no boundary around indicator | `RepaintBoundary` |
| Jank when first showing blur/gradient animation | shader warm-up (Skia) | Impeller; or warm custom shaders |
| Memory spikes after scrolling images | oversized decode | `cacheWidth`, `ResizeImage`, `Image.network` + CDN sizes |
| Battery drain idle | infinite animation on a static screen | stop when idle/hidden |
| Animation stutters on rotation/fold | rebuild + relayout of heavy tree | cache computed layout, avoid work in `build` |
| `Opacity(opacity: 0)` still costs | widget still laid out/painted partially | `Visibility`/`Offstage` or conditional |

## Checklist

- [ ] Profiled on a low-end real device in profile mode
- [ ] Animation touches only transform/opacity where possible
- [ ] No `saveLayer`-heavy effects in lists/animations (check overlay "raster cache")
- [ ] Reduced motion + lifecycle pause implemented
- [ ] Frame-time test (traceAction) for the critical scroll/transition
