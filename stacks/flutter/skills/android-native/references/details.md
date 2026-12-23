# Android details (snapshot 2026-12-21)

# Android Native (baseline: Android 17 / API 37)

## Toolchain (verified Dec 2026)

| Tool | Version |
|---|---|
| Android Gradle Plugin | 9.3.1 (Flutter 3.50 template default); 9.5.0 is the newest documented. Flutter 3.50 rejects AGP 10+. |
| Gradle | 9.5.0 for AGP 9.3; AGP 9.4/9.5 need Gradle 9.6.0. Gradle 9 needs JDK 17+. |
| Kotlin | 2.4.x (Compose docs show 2.4.10; Flutter 3.50 template KGP 2.4.20). |
| Compose BOM | 2026.12.00 (latest per docs). Compose 1.12+ requires `compileSdk 37` and AGP 9. |
| compileSdk / targetSdk | compileSdk 37 for newest libraries. Play requires targetSdk 36 minimum since Aug 31, 2026. |

AGP 9 turns on the new DSL and built-in Kotlin. Remove the separate `org.jetbrains.kotlin.android` plugin when migrating; use `org.jetbrains.kotlin.plugin.compose` for Compose. Do not use dynamic versions like `9.5.+`.

## Google Play target API

- New apps and updates: target Android 16 (API 36) or higher (deadline Aug 31, 2026; extension to Nov 1, 2026 was available).
- Wear OS / Automotive: API 35. TV / XR: API 34 (check Play Console policy page for the current table).
- Apps targeting API 37 will face additional policy items reported to start Jan 27, 2027 (Contact Picker instead of broad READ_CONTACTS; Location Button for one-time precise location). Verify on the Play policy page before relying on this.

## Android 17 (API 37) behavior changes to handle

All apps (when running on 17):
- Per-app memory limits based on device RAM. Find leaks; check `ApplicationExitInfo` for `MemoryLimiter` exits.
- SMS OTP protection extended to WebOTP format; use SMS Retriever / SMS User Consent.
- Keystore key-count cap (50,000 for targetSdk 37 apps).
- Cross-profile loopback blocked by default. Implicit URI grants on `ACTION_SEND` etc. are going away; add `FLAG_GRANT_READ_URI_PERMISSION` explicitly.
- IME visibility is not restored after unhandled configuration change.

targetSdk 37 only:
- No orientation/resizability opt-out on large screens (sw > 600dp); games exempt. Build adaptive layouts.
- Static final fields are unmodifiable; lock-free `MessageQueue`; ECH enabled for TLS; stricter local-network permission model; RemoteViews memory limit.

## Compose rules

- Single `UiState` per screen from a `ViewModel`; collect with `collectAsStateWithLifecycle()`.
- Hoist state; stateless composables take state + lambdas.
- `remember`/`derivedStateOf` correctly; stable keys in `LazyColumn`.
- Use adaptive APIs (`WindowSizeClass`, `NavigationSuiteScaffold`) not fixed phone layouts.
- Previews for each major state.

## Manifest and permissions

- Set `android:exported` explicitly on every component with an intent filter.
- Declare foreground service types and request only what you use.
- Prefer photo picker, Contact Picker, Location Button, and system document picker over broad permissions.
- Network: Network Security Config; do not rely on `usesCleartextTraffic`.

## Flutter's android/ folder

- Keep `android/settings.gradle.kts` plugin versions at Flutter's required minimums or above (AGP ≥ 9.1.1, Gradle ≥ 9.3.1, KGP ≥ 2.4.10, JDK 17).
- Plugins must support AGP 9 / built-in Kotlin. Check `android.builtInKotlin` in `gradle.properties` when debugging plugin build failures.
- Use `flutter.compileSdkVersion` etc. from the Flutter Gradle plugin unless a library forces a higher value.
- Run `flutter doctor -v` to verify the JDK Flutter uses.

## Commands

```
./gradlew :app:assembleDebug
./gradlew :app:lintDebug :app:testDebugUnitTest
./gradlew :app:connectedDebugAndroidTest
./gradlew dependencies --configuration releaseRuntimeClasspath
```
