# Memory leaks, startup time, app size, battery

Read when: memory grows over time, OOM kills, slow cold start, large APK/IPA, battery/network drain.
Targets: Flutter 3.50, DevTools Memory, `--analyze-size`. Sources: docs.flutter.dev/perf/app-size, /perf/memory (verify flags).

## Memory leaks

Find: DevTools → Memory → take snapshot, repeat the suspect flow 5×, force GC, take snapshot, diff; filter to your package; look for growing counts of `State`, controllers, streams, big lists. Use "Trace allocations" for a class. `leak_tracker` runs in debug and flags undisposed `ChangeNotifier`/controllers; `flutter test` with `LeakTesting` (verify API: `leak_tracker_flutter_testing`) fails tests that leak.

| Leak source | Fix |
|---|---|
| `AnimationController`, `TextEditingController`, `FocusNode`, `ScrollController`, `TabController`, `PageController` not disposed | `dispose()` in `State`; use `flutter_hooks` or provider `ref.onDispose` |
| `StreamSubscription`/`Timer` not cancelled | cancel in dispose |
| Listeners (`addListener`, `WidgetsBinding.addObserver`) not removed | remove in dispose |
| Closures capturing `State/BuildContext` kept in singletons | pass ids, not contexts; weak refs (`WeakReference`) if needed |
| Unbounded caches (lists, `Map`), image cache | LRU with max size; `imageCache.clear()` on memory pressure (`didHaveMemoryPressure`) |
| Platform view/native handles (FFI `Pointer`, `NativeFinalizer` missing) | free in `dispose`; attach `NativeFinalizer` |
| Riverpod providers `keepAlive` holding large data | autoDispose by default |

```dart
class _S extends State<W> with WidgetsBindingObserver {
  @override void didHaveMemoryPressure() { PaintingBinding.instance.imageCache..clear()..clearLiveImages(); }
}
```
Android native: `adb shell dumpsys meminfo <pkg>` (watch Graphics, Native heap); Android 17 applies per-app memory limits (see the Android skill): heavy image/GPU use can cause kills sooner. iOS: Instruments Allocations/Leaks, `os_proc_available_memory()` warnings.

## Startup (cold start)

Measure: `flutter run --profile --trace-startup` writes `build/start_up_info.json` (`timeToFirstFrameMicros`, `timeToFrameworkInitMicros`); Android `adb shell am start -W`, Macrobenchmark `StartupTimingMetric`; iOS Instruments App Launch / MetricKit.

| Phase | Typical cost | Lever |
|---|---|---|
| Engine init | 100-300 ms | fewer plugins; Android: baseline profile, `android:hardwareAccelerated` default |
| `main()` before `runApp` | yours | `await` only critical: config, crash reporter, DI core |
| First build | yours | skeleton screen; lazy providers |
| After first frame | yours | run analytics, Firebase non-critical, remote config via `unawaited`/`addPostFrameCallback` |

```dart
Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await bootCritical();                 // env, crash handlers
  runApp(const ProviderScope(child: App()));
  WidgetsBinding.instance.addPostFrameCallback((_) => unawaited(bootDeferred()));
}
```
Keep splash native until first frame (`flutter_native_splash`, `FlutterNativeSplash.preserve/remove`, verify) rather than a Dart splash that delays interactivity. Avoid reading big JSON/assets at start; move to isolates or lazy. Deferred components (Android) / deferred imports (`import ... deferred as x`) for rarely used heavy features (web: deferred loading works; Android dynamic feature modules: verify current support).

## App size

```bash
flutter build apk --analyze-size --target-platform android-arm64     # prints, writes *-code-size-analysis_*.json
flutter build appbundle --release --obfuscate --split-debug-info=build/symbols
flutter build ios --analyze-size --release --no-codesign
dart devtools --appSizeBase=old.json --appSizeTest=new.json          # diff two builds
```
| Contributor | Action |
|---|---|
| Assets (images, fonts, Lottie) | WebP/AVIF, subset fonts (`flutter build --tree-shake-icons` is default for icon fonts), remove unused |
| Dart code size | `--split-debug-info` removes symbols; drop heavy packages; avoid generated JSON bloat |
| Native libs | ship only needed ABIs (arm64-v8a via App Bundle splits); strip debug symbols; 16 KB page-size aligned libs |
| Plugins | each adds native deps (ML Kit, Firebase) → audit with the size tool; use on-demand modules |
| Android | App Bundle + R8 (`minifyEnabled`, `shrinkResources`) |
| iOS | App Thinning handles slicing; remove unused archs/bitcode n/a; compare "App Store size", not IPA |
Set a size budget in CI: parse the JSON or `stat` the AAB and fail on +X % growth.

## Battery and network

| Issue | Fix |
|---|---|
| Polling | push/WebSocket, or exponential backoff with `connectivity_plus`-gated sync |
| Many small requests | batch, HTTP/2 reuse (one `Dio`/`http.Client` instance), caching headers (ETag) |
| Location | lowest accuracy/interval; stop updates when not needed |
| Wake locks / foreground services | only for user-visible work; declare service types |
| Background sync | WorkManager/BGTask with constraints; coalesce |
| Animations when hidden | `TickerMode`, pause on `AppLifecycleState.paused` |
Profile: Android Studio Energy Profiler / `adb shell dumpsys batterystats`, Xcode Energy Log.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Memory rises each navigation | pages hold subscriptions | dispose; check `leak_tracker` |
| `TimeToFirstFrame` doubled after adding SDK | SDK init in `main()` | defer |
| AAB big with 3 ABIs in APK | universal APK | ship AAB; `--split-per-abi` for sideload |
| Size unchanged after removing package | still imported/assets | re-run analyzer, `flutter pub deps` |
| OOM on low-end Android | giant bitmaps | decode size; `largeHeap` is not a fix |

## Checklist

- [ ] Leak check (snapshot diff) on navigation-heavy flows
- [ ] Startup measured; deferred init after first frame
- [ ] Size analysed per release; budget enforced
- [ ] Polling replaced or backed off
