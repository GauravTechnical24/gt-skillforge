# AGENTS.md (Android (Kotlin, Compose))
Stack: Kotlin · Jetpack Compose · ViewModel + StateFlow · Hilt (KSP) · Room · Navigation 3 · Gradle version catalog · AGP 9
Commands: `./gradlew ktlintCheck detekt lintDebug testDebugUnitTest assembleDebug`
Rules: state hoisting, one UiState per screen, no Context in ViewModels; `collectAsStateWithLifecycle`; adaptive layouts by window size class; no secrets in the APK; targetSdk 36+ for Play; R8 on in release and test the release build.
Skills to use: android-compose, android-architecture, android-navigation, android-networking, android-background-work, android-security, android-gradle, android-testing-perf, android-play-release.
