# AGENTS.md (Android (Kotlin, Compose))
Stack: Kotlin · Jetpack Compose · ViewModel + StateFlow · Hilt · Room · Gradle version catalog
Commands: `./gradlew ktlintCheck detekt testDebugUnitTest assembleDebug`
Rules: state hoisting, one UiState per screen, no Context in ViewModels; collect flows with `collectAsStateWithLifecycle`; targetSdk 36+ for Play; minify with R8 in release and test the release build.
Skills to use: android-compose, android-architecture, android-gradle, android-testing-perf.
