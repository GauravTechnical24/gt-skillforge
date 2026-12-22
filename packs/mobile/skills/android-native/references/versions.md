# Android Reference (snapshot 2026-12-21)

## Platform

| Item | Value |
|---|---|
| Latest Android | **Android 17 (API 37)**, released June 16, 2026 (Pixel first) |
| Previous | Android 16 (API 36) |
| Play target API | New apps and updates must target **API 36+** (deadline Aug 31, 2026; extension to Nov 1, 2026 was available) |
| Wear OS / Auto OS | API 35+ |
| TV / XR | API 34+ (TV existing apps 33+ for compliance; check Play page) |

## Build toolchain

| Tool | Version | Notes |
|---|---|---|
| AGP | 9.5.0 (newest documented); 9.3.1 is Flutter 3.50's default | AGP 9 = new DSL + built-in Kotlin by default |
| Gradle | 9.6.0 for AGP 9.4/9.5; 9.5.0 for AGP 9.3 | JDK 17+ required |
| Kotlin | 2.4.10 (Compose docs), 2.4.20 (Flutter template) | AGP 8.13.2 supports Kotlin 2.3 via R8 |
| Jetpack Compose BOM | **2026.12.00** | Compose 1.12+ needs compileSdk 37 + AGP 9 |
| Compose 1.11 (Apr 2026) | v2 test APIs default, trackpad events, `@PreviewWrapper`, Style API experimental | |

Do not use dynamic AGP versions (`9.5.+`).

## Android 17 behavior changes

**All apps:** app memory limits by device RAM; SMS OTP protection extends to WebOTP; Keystore key-count limit; block cross-profile loopback; implicit URI grant removal path (explicit grants needed; Android 18 stops auto-granting); IME visibility not restored after unhandled config change; touchpad pointer-capture relative events; `usesCleartextTraffic` deprecation planned.
**targetSdk 37:** no orientation/resizability opt-out on large screens (games exempt); static final fields unmodifiable; lock-free MessageQueue; ECH for TLS (`<domainEncryption>`); local network permission/picker model; RemoteViews memory limit; accessibility text-change types.

## Platform direction

- "Compose first": new Android APIs, libraries and tools target Compose first.
- AppFunctions (alpha Jetpack library) expose app actions to AI agents.
- Adaptive-first: support any window size, free-form windowing, desktop mode, bubbles, desktop PiP.

## Policy items to verify

- Reported Play policy starting **Jan 27, 2027** for apps targeting API 37: Contact Picker where broad `READ_CONTACTS` isn't core; Android Location Button for one-time precise location. Source was a third-party tracker; confirm on the Play Console policy pages.

## Official links

- Behavior changes (all apps): https://developer.android.com/about/versions/17/behavior-changes-all
- Behavior changes (targeting 17): https://developer.android.com/about/versions/17/behavior-changes-17
- Android 17 announcement: https://android-developers.googleblog.com/2026/06/Android-17.html
- Play target API requirements: https://support.google.com/googleplay/android-developer/answer/11926878
- Target SDK migration guide: https://developer.android.com/google/play/requirements/target-sdk
- AGP release notes & compatibility: https://developer.android.com/build/releases/gradle-plugin
- AGP roadmap: https://developer.android.com/studio/releases/gradle-plugin-roadmap
- Compose setup / BOM: https://developer.android.com/develop/ui/compose/setup-compose-dependencies-and-compiler
- Compose BOM mapping: https://developer.android.com/develop/ui/compose/bom/bom
- Kotlin docs: https://kotlinlang.org/docs/home.html
- Jetpack releases: https://developer.android.com/jetpack/androidx/versions
- Android Studio releases: https://developer.android.com/studio/releases
- Architecture guide: https://developer.android.com/topic/architecture
- Security best practices: https://developer.android.com/privacy-and-security/security-tips
- Android Developers Blog: https://android-developers.googleblog.com

## Min SDK note

Flutter 3.50 apps default to the Flutter-defined `minSdk` (use `flutter.minSdkVersion`). Many 2026 SDKs require minSdk 24+ and compileSdk 36+. Check each SDK's release notes.
