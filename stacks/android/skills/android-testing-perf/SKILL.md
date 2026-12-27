---
name: android-testing-perf
description: Use when testing or profiling a native Android app: unit tests, Compose UI tests, Hilt test setup, Macrobenchmark, Baseline Profiles, R8 checks, ANRs, memory and startup.
---
# Android testing and performance

## Test pyramid
- **Local unit tests** (`src/test`, JUnit + MockK/fakes + Turbine + `kotlinx-coroutines-test`): ViewModels, use cases, mappers, reducers. Fast, majority of tests.
- **Compose UI tests** (`createComposeRule`): semantics-based (`onNodeWithText`, `onNodeWithTag`, `assertIsDisplayed`); test a screen with fake state, not the whole app. Use `testTag` sparingly; prefer content descriptions/text that users see.
- **Instrumented tests** (`src/androidTest`) for Room (in-memory DB), navigation, permissions; **Hilt**: `@HiltAndroidTest` with `HiltAndroidRule`, replace modules with `@TestInstallIn`.
- **Screenshot tests** (Paparazzi/Roborazzi/Compose Preview Screenshot Testing) for UI regressions across font scale, dark mode and window sizes.
- Run on a gradle-managed device or CI emulator; disable animations in test config.

## ViewModel test pattern
```kotlin
@get:Rule val main = MainDispatcherRule()          // sets Dispatchers.Main to a test dispatcher
@Test fun showsItems() = runTest {
    val vm = FeedViewModel(FakeRepo(items))
    vm.state.test { assertEquals(Loading, awaitItem()); assertEquals(Loaded(items), awaitItem()) }
}
```
Test loading, success, empty, error, retry, and process-death restore (`SavedStateHandle`).

## Performance workflow
1. **Measure on a release-like build** (`release` with R8, or a `benchmark` build type), real device, not a debug emulator.
2. **Macrobenchmark** (`androidx.benchmark:benchmark-macro-junit4`): startup (`StartupTimingMetric`), scroll jank (`FrameTimingMetric`) for critical journeys.
3. **Baseline Profiles** generated with a Macrobenchmark rule and shipped in the app module to speed first launch and scrolling.
4. **Compose**: check recomposition counts (Layout Inspector), keep state reads late, stable parameters, `key` in lazy lists, `derivedStateOf`, avoid allocations in composition, `remember` expensive work; use Compose compiler reports.
5. **Startup**: defer SDK init (App Startup, lazy), avoid disk/network on the main thread, trim `Application.onCreate`.
6. **Memory**: leaks via LeakCanary (debug), bitmap sizing (Coil with proper sizes), avoid holding Activity/Context in singletons.
7. **Strict mode and ANR**: `StrictMode` in debug; no I/O on main; ANRs from Play Console vitals + traces; long work in WorkManager/coroutines on `Dispatchers.IO`.
8. **Size**: R8 full mode, resource shrinking, App Bundles, check with APK Analyzer; keep rules minimal and test the release build (reflection/serialization needs keep rules).

## Profilers
Android Studio profilers, Perfetto traces (system tracing), `adb shell dumpsys gfxinfo <pkg>` for frames, Play Console Android vitals for field data.

## References
| File | Read when |
|---|---|
| `references/testing-recipes.md` | dependencies, dispatcher rule, Turbine, Compose/Room/Worker/network tests, managed devices |
| `references/baseline-profiles-benchmarks.md` | Baseline/Startup Profiles, Macrobenchmark, startup fixes, tracing, Play vitals |

## Done
Unit + UI tests for the changed screen · release build smoke-tested with R8 · no new main-thread I/O · benchmark numbers compared before/after for perf work.
