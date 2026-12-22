# AGENTS.md (Android native)
Stack: Kotlin 2.4 · Jetpack Compose (BOM 2026.12.00) · AGP 9.x / Gradle 9.5+ · Hilt · Room · compileSdk 37
Commands: `./gradlew :app:assembleDebug :app:lintDebug :app:testDebugUnitTest`
Rules: one UiState per screen from a ViewModel; `collectAsStateWithLifecycle`; adaptive layouts (no orientation locks); explicit `android:exported`; target API per Play policy.
Skills to use: android-compose, android-architecture, android-gradle, mobile-test.
