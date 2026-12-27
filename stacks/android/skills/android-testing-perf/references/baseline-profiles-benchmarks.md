# Baseline Profiles, Macrobenchmark, startup and vitals

Read when: improving startup or scroll performance, generating Baseline/Startup Profiles, or reading Play vitals. Targets androidx.benchmark 1.5.x, profileinstaller 1.4.x, Baseline Profile Gradle plugin (verify versions; AGP 9 compatible).

## Module setup
Create a `:baselineprofile` module (Studio: New Module > Baseline Profile Generator) of type `com.android.test` targeting `:app`.
```kotlin
// :app
plugins { alias(libs.plugins.androidx.baselineprofile) }
dependencies { implementation(libs.androidx.profileinstaller); baselineProfile(projects.baselineprofile) }
baselineProfile { saveInSrc = true; dexLayoutOptimization = true; mergeIntoMain = true }
// :baselineprofile
plugins { alias(libs.plugins.android.test); alias(libs.plugins.androidx.baselineprofile) }
android { targetProjectPath = ":app"; testOptions.managedDevices { localDevices { create("pixel6Api34") { device = "Pixel 6"; apiLevel = 34; systemImageSource = "aosp" } } } }
baselineProfile { managedDevices += "pixel6Api34"; useConnectedDevices = false }
dependencies { implementation(libs.androidx.benchmark.macro.junit4); implementation(libs.androidx.test.uiautomator) }
```
Use an AOSP (rooted) image or API 33+ device; Google Play images cannot generate profiles on older APIs.

## Generator
```kotlin
@RunWith(AndroidJUnit4::class)
class Generator {
    @get:Rule val rule = BaselineProfileRule()
    @Test fun generate() = rule.collect(packageName = "com.example.app", includeInStartupProfile = true) {
        pressHome(); startActivityAndWait()
        device.findObject(By.res("feed_list")).also { it.setGestureMargin(device.displayWidth / 5); it.fling(Direction.DOWN) }
        device.waitForIdle()
    }
}
```
- Cover critical user journeys only: cold start, first scroll, main navigation, one detail open. Not every screen.
- Run `./gradlew :app:generateBaselineProfile` (or `generateReleaseBaselineProfile`); commit `app/src/main/baseline-prof.txt`. Regenerate each release/major dependency update (CI nightly).
- Libraries (Compose, Room, etc.) ship their own profiles; yours covers app code. Libraries you publish: `BaselineProfileRule` + `filter {}`.
- Startup profile (`includeInStartupProfile = true`) enables DEX layout optimization (R8 reorders classes).
- Verify installed: `adb shell dumpsys package dexopt | grep -A3 <pkg>` shows `speed-profile`; Play cloud profiles take days to apply to new installs.

## Macrobenchmark
```kotlin
@RunWith(AndroidJUnit4::class)
class StartupBench {
    @get:Rule val rule = MacrobenchmarkRule()
    @Test fun coldNone() = bench(CompilationMode.None())
    @Test fun coldBaseline() = bench(CompilationMode.Partial(BaselineProfileMode.Require))
    private fun bench(mode: CompilationMode) = rule.measureRepeated(
        packageName = "com.example.app", metrics = listOf(StartupTimingMetric()),
        iterations = 10, startupMode = StartupMode.COLD, compilationMode = mode) { pressHome(); startActivityAndWait() }
}
```
- Scroll: `FrameTimingMetric()`; `setupBlock`, `device.findObject(By.res(..)).fling(...)`. Add `TraceSectionMetric("MySection")` with `androidx.tracing:tracing-ktx` `trace("MySection") {}` for custom spans.
- Target a non-debuggable `benchmark` build type; real device; stable thermal state (airplane mode, charge, wait between runs); compare medians P50/P90/P99 of 10+ iterations.
- Gate regressions in CI (Firebase Test Lab or device farm), store JSON results, alert on > 10% regression.
- Microbenchmark (`androidx.benchmark:benchmark-junit4`) for hot pure-code paths only.

## Startup checklist
| Cause | Fix |
|---|---|
| Heavy `Application.onCreate` | App Startup initializers lazy, async SDK init, `Startup` library `Initializer`s only for must-have |
| ContentProvider auto-init SDKs | disable with `tools:node="remove"` and init lazily |
| DI graph built eagerly | `Lazy<T>`/`Provider<T>`; avoid `@Singleton` heavy creation |
| First frame waits on network/DB | show cached/skeleton UI, `SplashScreen` API `setKeepOnScreenCondition` only briefly |
| Reflection/serialization warmup | codegen; baseline profile |
| Disk IO on main | `StrictMode` (debug) finds it |
Use `reportFullyDrawn()` / `ReportDrawn` composables to mark TTFD when content is shown.

## Tools
- System trace: Android Studio Profiler > "Capture system activities", or Perfetto UI (`ui.perfetto.dev`) with `adb shell perfetto`; look for main thread slices > 16 ms, `Choreographer#doFrame`, GC.
- Layout Inspector (recomposition counts), Memory Profiler heap dump, LeakCanary (debug only).
- `adb shell am start -W -n pkg/.MainActivity` for quick TotalTime.
- Compose compiler metrics for unstable classes.

## Play Console vitals (field data)
| Metric | Bad-behavior threshold (verify in Play Console) |
|---|---|
| User-perceived crash rate | 1.09% overall |
| User-perceived ANR rate | 0.47% overall |
| Excessive wakeups / stuck partial wakelocks / slow start | per-device thresholds |
Crossing thresholds reduces store visibility. Use Android vitals reports (cold start > 5 s is "slow"), Crashlytics, and `ApplicationExitInfo` for field ANR/native crash reasons.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Profile "not applied" | benchmark build lacks profileinstaller/baseline | add `profileinstaller`; use `CompilationMode.Partial(Require)` to fail fast |
| Noisy results | thermal, emulator, debuggable | real device, `benchmark` type, more iterations |
| Generator can't find views | no `testTagsAsResourceId` | `Modifier.semantics { testTagsAsResourceId = true }` on root |
| Generator fails on CI | needs rooted emulator | AOSP managed device image |
| Profile stale | not regenerated | CI job regenerates per release |

## Checklist
- [ ] Baseline + startup profile committed; regenerated per release
- [ ] Startup and scroll benchmarks with numbers recorded before/after
- [ ] Release R8 build measured, not debug
- [ ] Vitals dashboards watched after rollout
