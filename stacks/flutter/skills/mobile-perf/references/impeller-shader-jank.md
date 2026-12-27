# Impeller, shader jank and raster-thread cost

Read when: raster thread is slow, first-run animation jank, rendering artifacts after upgrades, or deciding about Impeller flags and custom shaders.
Targets: Flutter 3.50. Impeller is the default renderer on iOS, Android 10+ (since 3.44) and desktop (since 3.47) per the release notes in this repo's version reference; Skia fallback still exists on older Android and web. Source: docs.flutter.dev/perf/impeller (verify platform status before relying on it).

## What changed

Impeller precompiles shaders at build time and does not compile pipelines at draw time, so classic "shader compilation jank" (and the old SkSL warm-up workaround `--bundle-sksl-path`) no longer applies. If a trace shows first-run jank, look for: asset/image decode, Dart work, first-time platform view creation, large `saveLayer`, or custom `FragmentProgram` loading.

## Flags and diagnostics

| Task | How |
|---|---|
| Confirm backend | run with `flutter run --profile -v` and look for the "Using the Impeller rendering backend (Metal/Vulkan/OpenGLES)" line |
| Disable (debug a bug only) | iOS `Info.plist`: `FLTEnableImpeller` = false (verify key); Android manifest meta-data `io.flutter.embedding.android.EnableImpeller` = false; desktop: `--no-enable-impeller` (verify). Opt-outs may be removed in later releases |
| Force on older engine | `flutter run --enable-impeller` |
| Android backend | Vulkan default with OpenGLES fallback; `io.flutter.embedding.android.ImpellerBackend` meta-data (verify) |
| Inspect | DevTools Performance; Xcode Metal HUD and GPU frame capture (iOS); Android GPU Inspector / RenderDoc |
File a Flutter issue with a minimal repro when only one renderer shows a visual bug; do not ship the opt-out long term.

## Raster-expensive operations

| Operation | Why | Alternative |
|---|---|---|
| `saveLayer` (Opacity on complex trees, `ShaderMask`, `ColorFiltered`, clip with `antiAliasWithSaveLayer`) | offscreen buffers | animate alpha via `FadeTransition`, apply opacity to a single leaf, avoid nested layers |
| `BackdropFilter` blur | needs a copy of the framebuffer | limit area, avoid in scrolling lists, use one per screen |
| Large blur shadows/`ImageFilter.blur` | fill rate | smaller radius, static asset |
| Huge images / many layers | texture memory and bandwidth | downscale, `cacheWidth`, flatten with `RepaintBoundary` only if static |
| Platform views (Android hybrid composition, iOS UiKitView) | extra surfaces, sync cost | use sparingly; map/webview screens separate; Android HC++ opt-in (3.44, verify) |
| Clipping many rounded rects | repeated clip | `DecoratedBox` with `borderRadius`; `Clip.hardEdge` when edges are straight |
| Complex `CustomPainter` per frame | CPU + raster | cache with `Picture`/`ui.Image` (`RepaintBoundary` + `shouldRepaint` false), `isComplex`/`willChange` hints |

DevTools: Performance → enable "Show raster cache" / layer boundaries overlay ("Highlight repaints"). A layer that flashes repaint colors every frame needs a `RepaintBoundary` or a simpler paint.

## Custom fragment shaders

```yaml
flutter:
  shaders:
    - shaders/wave.frag
```
```dart
final program = await ui.FragmentProgram.fromAsset('shaders/wave.frag'); // load once, cache
final shader = program.fragmentShader()..setFloat(0, time)..setFloat(1, size.width)..setFloat(2, size.height);
canvas.drawRect(rect, Paint()..shader = shader);
```
Rules: GLSL compiled at build (`impellerc`), load once at startup/on first use before animations; set uniforms in index order; supported features are limited (no arbitrary GLSL: verify docs: "Writing and using fragment shaders"). Test on low-end devices; fall back to a static gradient when `FragmentProgram` fails (web/Skia-limited cases).

## Rendering regressions after upgrade

| Symptom | Check |
|---|---|
| Text slightly different / goldens change | engine text changes: review diffs, regenerate |
| Blur or shadow looks different | Impeller blur implementation; adjust sigma |
| Flicker with platform views | try `Hybrid Composition++`/texture layer mode docs (verify), update the plugin |
| Missing frames on Android emulator | emulator GPU: use host GPU (`-gpu host`) or test on device |

## Web renderers

Flutter web: CanvasKit (default) or skwasm (Wasm build `flutter build web --wasm`; needs headers COOP/COEP for multi-threaded mode: verify). HTML renderer removed. See the web skill for deployment headers.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Old guides say "warm up shaders with SkSL" | pre-Impeller advice | skip; measure instead |
| Raster time high on list of blurred cards | per-item `BackdropFilter` | remove or pre-blur images |
| Fade animation janky | `Opacity` widget over big subtree | `FadeTransition` on smaller subtree/`RepaintBoundary` |
| App looks different on Android < 10 | Skia fallback | test minSdk device |

## Checklist

- [ ] Backend confirmed in logs; no leftover opt-out flags
- [ ] No `saveLayer`-heavy widgets in scrolling lists
- [ ] Fragment programs loaded once and cached
- [ ] Rendering checked on lowest supported Android and iOS devices
