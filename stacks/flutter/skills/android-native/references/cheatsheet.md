# Android Cheatsheet

## Gradle version catalog (libs.versions.toml), Dec 2026 baseline

```toml
[versions]
agp = "9.3.1"          # Flutter 3.50 template default; 9.5.0 newest documented
kotlin = "2.4.20"      # KGP; Compose docs show 2.4.10
composeBom = "2026.12.00"

[plugins]
android-application = { id = "com.android.application", version.ref = "agp" }
kotlin-compose      = { id = "org.jetbrains.kotlin.plugin.compose", version.ref = "kotlin" }

[libraries]
compose-bom = { module = "androidx.compose:compose-bom", version.ref = "composeBom" }
```

`gradle-wrapper.properties`: `distributionUrl=https\://services.gradle.org/distributions/gradle-9.5.0-bin.zip` (9.6.0 for AGP 9.4/9.5).
AGP 9: built-in Kotlin, so do not apply `org.jetbrains.kotlin.android`.

## app/build.gradle.kts essentials

```kotlin
android {
    namespace = "com.example.app"
    compileSdk = 37            // newest Compose/AndroidX; compileSdk != targetSdk
    defaultConfig {
        minSdk = 24
        targetSdk = 36         // Play minimum today; move to 37 after testing behavior changes
    }
    buildTypes { release { isMinifyEnabled = true; isShrinkResources = true } }
}
```

## ADB

```
adb devices
adb install -r app-debug.apk
adb logcat -b crash
adb logcat *:E
adb shell am memory-limiter status       # Android 17 devices that impose limits
adb shell dumpsys activity exit-info <pkg>
adb shell pm grant <pkg> android.permission.POST_NOTIFICATIONS
```

## Compose skeleton

```kotlin
@Composable
fun Screen(vm: ScreenViewModel = hiltViewModel()) {
    val state by vm.uiState.collectAsStateWithLifecycle()
    ScreenContent(state, onAction = vm::onAction)
}
```

## Manifest reminders

- `android:exported` explicit; foreground service types; `<queries>` narrow.
- No `usesCleartextTraffic="true"`; use network security config.
- Large screens: no fixed `screenOrientation` or `resizeableActivity="false"` (ignored for targetSdk 37 on sw > 600dp).

## Play Console checks

Data Safety form, content rating, target API, permissions declarations, 64-bit, AAB, app signing, pre-launch report.
