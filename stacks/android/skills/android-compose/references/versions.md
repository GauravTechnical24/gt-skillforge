# Android versions (checked 2026-12-21)

- Android 17 = API 37 (released 2026-06-16). Play requires targetSdk 36 since 2026-08-31; Android's blog says API 37 required by Aug 2027. Re-check Play Console policy.
- Compose BOM 2026.12.00; Compose 1.12+ needs compileSdk 37 and AGP 9. Material 3 Adaptive: version independently of the BOM.
- androidx.window 1.5.0 stable: large (1200-1599dp) and extra-large (≥1600dp) width classes.
- Kotlin 2.4.x. Compose compiler = `org.jetbrains.kotlin.plugin.compose` (matches Kotlin version).
- At targetSdk 37, orientation/resizability/aspect-ratio restrictions are ignored for smallest width ≥600dp (games exempt).
- Sources: developer.android.com (Android 17 behavior changes, Compose BOM mapping, androidx.window releases).
