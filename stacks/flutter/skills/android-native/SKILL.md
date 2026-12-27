---
name: android-native
description: Use for Kotlin, Jetpack Compose, Gradle/AGP, AndroidManifest, permissions, Android 17 (API 37) behavior and Play target API, native or in Flutter android/.
---

# Android (baseline Android 17 / API 37, checked 2026-12-21)

## Rules

- Toolchain: AGP 9.x (new DSL, built-in Kotlin: remove the separate `kotlin-android` plugin; use `kotlin.plugin.compose`), Gradle 9.5+/9.6 per AGP, JDK 17+, Kotlin 2.4.x, Compose BOM 2026.12.00 (verify before pinning). In Flutter, keep `android/` at or above Flutter's minimums; AGP 10+ is rejected.
- Compose: one `UiState` per screen from a `ViewModel`, `collectAsStateWithLifecycle()`, hoisted state, stable `LazyColumn` keys, previews per state.
- Adaptive: `WindowSizeClass`, `NavigationSuiteScaffold`, `ListDetailPaneScaffold`. At targetSdk 37, orientation/resizability/aspect-ratio locks are ignored at ≥600dp.
- Manifest: explicit `android:exported`, foreground service types, least-privilege permissions; prefer photo picker, Contact Picker, Location Button.
- Android 17 for all apps: per-app memory limits, SMS OTP protection, explicit URI grant flags, IME restore change. See `references/details.md`.
- Play: targetSdk 36 required since Aug 31, 2026. Check Play Console policy for the current date.
- Never use dynamic dependency versions.

## Commands

```
./gradlew :app:assembleDebug :app:lintDebug :app:testDebugUnitTest
./gradlew :app:connectedDebugAndroidTest
```

## References

| File | Read when |
|---|---|
| `references/versions.md` | exact toolchain, SDK and policy versions |
| `references/details.md` | Android 17 changes, Compose rules, Flutter android/ notes |
| `references/cheatsheet.md` | version catalog, adb, manifest, Play checks |
| `references/flutter-android-integration.md` | editing android/ in Flutter: manifest, deep links, edge-to-edge, background work, add-to-app |
| `references/kotlin-compose-patterns.md` | native Kotlin/Compose, ViewModel, coroutines, adaptive UI, tests |
