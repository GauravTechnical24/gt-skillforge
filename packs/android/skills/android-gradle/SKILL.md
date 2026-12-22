---
name: android-gradle
description: Use for Android build config: AGP 9, Gradle, Kotlin, version catalogs, signing, R8, manifest, Play target API and release bundles.
---

# Android build and release

- **Toolchain (checked 2026-12-21):** AGP 9.x (new DSL, built-in Kotlin: drop the separate `kotlin-android` plugin), Gradle 9.5+ (AGP 9.4/9.5 need 9.6), JDK 17+, Kotlin 2.4.x. Never use dynamic versions (`9.5.+`).
- Version catalog `gradle/libs.versions.toml`; one place for versions; commit the wrapper and lock only what the project already locks.
- `compileSdk` = newest stable; `targetSdk` per Play policy (36 required now; plan 37); `minSdk` per product need.
- Signing: keystore and passwords outside the repo (CI secrets / `~/.gradle/gradle.properties`); Play App Signing.
- R8/minify on release with keep rules for reflection/serialization; upload mapping file; test the release build, not only debug.
- Manifest: explicit `android:exported`, least permissions, foreground service types, Network Security Config (no cleartext).
- 16 KB page-size compatibility for native libraries.
- Release: `./gradlew :app:bundleRelease`, internal track → closed → staged rollout; watch ANR/crash rates.
- Speed: configuration cache, build cache, `org.gradle.parallel=true`; `./gradlew --scan` or profile before tuning.

Commands: `./gradlew :app:assembleDebug :app:lintDebug :app:testDebugUnitTest`, `./gradlew dependencies --configuration releaseRuntimeClasspath`.
Version facts: `android-compose/references/versions.md`. Flutter's `android/` folder uses the same minimums as `flutter-dart` (mobile pack).
