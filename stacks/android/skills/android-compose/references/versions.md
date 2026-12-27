# Android versions (checked 2026-12-25)

Read when: pinning versions or planning targetSdk/compileSdk bumps.

| Item | Value | Source / note |
|---|---|---|
| Android 17 | API 37, released 2026-06-16 | developer.android.com/about/versions |
| Play targetSdk | 36 required since 2026-08-31; API 37 by Aug 2027 | verify in Play Console policy |
| Compose BOM | 2026.12.00 (Compose UI 1.13.x, Material3 1.5.0) | verify BOM mapping page |
| Compose 1.12+ | needs compileSdk 37 and AGP 9 | |
| Material 3 Adaptive | 1.3.0 stable; version outside BOM | androidx releases |
| androidx.window | 1.5.1 stable (large 1200-1599dp and extra-large >=1600dp width classes) | |
| Navigation 3 | 1.2.2 stable | androidx releases |
| Lifecycle | 2.11.1 stable (2.12 rc) | |
| Activity | 1.13.1 | |
| Hilt (androidx) | 1.4.0 | Dagger/Hilt core: verify |
| Room | 2.8.5 stable; a separate room3 3.0.x line exists (verify before choosing) | |
| DataStore | 1.3.0 | |
| WorkManager | 2.12.0 | |
| Benchmark / profileinstaller | benchmark 1.5.0 / profileinstaller 1.4.1 | |
| Credentials | 1.6.0 | |
| Kotlin | 2.4.x; Compose compiler = `org.jetbrains.kotlin.plugin.compose` | |
| AGP / Gradle | AGP 9.x / Gradle 9.5+ (AGP 9.4/9.5 need 9.6) | verify |

- At targetSdk 37, orientation/resizability/aspect-ratio restrictions are ignored for smallest width >= 600dp (games exempt).
- Sources: developer.android.com/jetpack/androidx/versions, developer.android.com/about/versions, Compose BOM mapping page.
