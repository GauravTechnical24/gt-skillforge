# Android integration for Flutter apps (android/ folder)

Read when: editing `android/` in a Flutter project: manifest, deep links, edge-to-edge, predictive back, foreground services, WorkManager, add-to-app, Gradle properties, or debugging Android-only behaviour.
Targets: Flutter 3.50, AGP 9.x, Gradle 9.x, Kotlin 2.4.x, JDK 17, compileSdk 37 allowed, targetSdk per Play policy. Sources: docs.flutter.dev/platform-integration/android, developer.android.com (verify).

## Project files that matter

| File | Purpose |
|---|---|
| `android/settings.gradle.kts` | plugin versions (AGP, KGP, `dev.flutter.flutter-plugin-loader`, google-services) |
| `android/build.gradle.kts` | repositories, rootProject build dir |
| `android/app/build.gradle.kts` | namespace, applicationId, flavors, signing, R8, `minSdk = flutter.minSdkVersion` |
| `android/gradle.properties` | `org.gradle.jvmargs=-Xmx4g`, `android.useAndroidX=true`, feature flags |
| `android/gradle/wrapper/gradle-wrapper.properties` | Gradle version |
| `android/app/src/main/AndroidManifest.xml` | components, permissions, deep links |
| `android/app/src/{debug,profile}/AndroidManifest.xml` | adds INTERNET for debug only: release needs it in main |
| `MainActivity.kt` | `FlutterActivity` (or `FlutterFragmentActivity` for plugins needing fragment/biometrics) |
Do not hand edit `GeneratedPluginRegistrant`. Keep Flutter's `minSdkVersion`/`compileSdk` defaults unless a plugin requires more.

## Manifest essentials

```xml
<uses-permission android:name="android.permission.INTERNET"/>
<application android:label="@string/app_name" android:icon="@mipmap/ic_launcher"
    android:enableOnBackInvokedCallback="true" android:allowBackup="false"
    android:dataExtractionRules="@xml/data_extraction_rules" android:networkSecurityConfig="@xml/network_security_config">
  <activity android:name=".MainActivity" android:exported="true" android:launchMode="singleTop"
      android:taskAffinity="" android:theme="@style/LaunchTheme"
      android:configChanges="orientation|keyboardHidden|keyboard|screenSize|smallestScreenSize|locale|layoutDirection|fontScale|screenLayout|density|uiMode"
      android:hardwareAccelerated="true" android:windowSoftInputMode="adjustResize">
    <intent-filter android:autoVerify="true">
      <action android:name="android.intent.action.VIEW"/><category android:name="android.intent.category.DEFAULT"/><category android:name="android.intent.category.BROWSABLE"/>
      <data android:scheme="https" android:host="app.example.com" android:pathPrefix="/share"/>
    </intent-filter>
  </activity>
  <meta-data android:name="flutterEmbedding" android:value="2"/>
</application>
```
Do not lock orientation/resizability for tablets/foldables: ignored at ≥600 dp on targetSdk 37 anyway. Verify `android:exported` on every component; merged-manifest check: `./gradlew :app:processReleaseMainManifest` then inspect `build/intermediates/merged_manifests/`.

## Deep links (App Links)

Host `https://app.example.com/.well-known/assetlinks.json` with package name and release SHA-256 fingerprints (Play App Signing fingerprint from Play Console, plus upload key for sideload tests). Test: `adb shell pm get-app-links com.example.app`, `adb shell am start -a android.intent.action.VIEW -d "https://app.example.com/share/1"`. Flutter handles the URL through the router (see the routing skill); when using go_router leave Flutter's default deep-linking enabled (verify the `flutter_deeplinking_enabled` meta-data default).

## Edge-to-edge, insets, predictive back

- Android 15+ enforces edge-to-edge for targetSdk 35+: draw under system bars, use `SafeArea`/`MediaQuery.viewPadding`; set `SystemUiOverlayStyle` for icon contrast.
- Predictive back: manifest flag above; Flutter `PopScope(canPop: ..., onPopInvokedWithResult: ...)`; custom route transitions use `PredictiveBackPageTransitionsBuilder` (verify name in `material_ui`).
- IME: `adjustResize` default; keyboard insets via `MediaQuery.viewInsets`.

## Background work

| Need | Use |
|---|---|
| Deferrable sync | WorkManager through `workmanager` plugin (verify); unique work + constraints; min periodic 15 min |
| User-visible ongoing task | foreground service with declared `android:foregroundServiceType` (location, mediaPlayback, dataSync (time-limited since Android 15), camera, microphone...), notification channel, permission per type |
| Exact alarms | `SCHEDULE_EXACT_ALARM`/`USE_EXACT_ALARM` policy-restricted; prefer inexact |
| Push | FCM high-priority; data messages wake the app briefly |
Check Doze/App Standby behaviour with `adb shell dumpsys deviceidle force-idle`.

## Gradle practices

- Version catalog `gradle/libs.versions.toml` for native deps; never dynamic versions.
- `./gradlew :app:dependencies --configuration releaseRuntimeClasspath` for conflicts; `./gradlew :app:lintRelease`.
- `kotlin { jvmToolchain(17) }`; with AGP 9 built-in Kotlin, don't apply `kotlin-android` plugin separately.
- Configuration cache/parallel: `org.gradle.configuration-cache=true`, `org.gradle.parallel=true` (verify plugin compatibility; disable if a plugin breaks).
- CI: `--no-daemon` off; cache `~/.gradle/caches`, wrapper.

## Add-to-app (Flutter module inside a native Android app)

`flutter create -t module my_flutter`; include via Gradle `include ':flutter'` or AAR (`flutter build aar`). Pre-warm: `FlutterEngineCache`; launch with `FlutterActivity.withCachedEngine("id").build(ctx)`; `FlutterFragment` for embedding in layouts. Share state via Pigeon. Multiple engines cost memory (~tens of MB each): use `FlutterEngineGroup`. Keep Flutter module Gradle plugin versions aligned with host AGP.

## Native testing and tools

| Task | Command |
|---|---|
| Unit | `./gradlew :app:testDebugUnitTest` |
| Instrumented | `./gradlew :app:connectedDebugAndroidTest` |
| Lint | `./gradlew :app:lintDebug` |
| Logs | `adb logcat -s flutter` |
| Install AAB | `bundletool build-apks --bundle=app.aab --connected-device --output=app.apks && bundletool install-apks --apks=app.apks` |
| Baseline profile/benchmark | Macrobenchmark module (benefits Android/Kotlin startup; limited for Dart code) |

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Release app has no network | INTERNET only in debug manifest | add to main |
| Deep link opens browser | `autoVerify` failed (assetlinks wrong fingerprint) | check `pm get-app-links`, Play signing SHA-256 |
| Bottom UI hidden under nav bar | edge-to-edge enforced | `SafeArea`, insets |
| Back gesture closes app unexpectedly | `PopScope` canPop true / predictive back flag | review `PopScope`, flag |
| Plugin fails after AGP 9 | plugin uses removed DSL | upgrade or patch |
| Foreground service crash on Android 14+ | missing type/permission | declare type + permission |
| Memory kills on Android 17 | per-app memory limits | profile images/GPU, reduce caches |

## Checklist

- [ ] Main manifest has INTERNET and explicit `exported`
- [ ] App Links verified with release fingerprints
- [ ] Edge-to-edge and back behaviour tested on API 35-37
- [ ] Gradle/AGP/KGP at or above Flutter minimums, catalog versions pinned
