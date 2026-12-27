# Dependencies and Foldable UI/UX Guide

Read when: choosing/adding packages and checking toolchain versions.

Snapshot 2026-12-21. Items marked (unverified) were not confirmed against a primary source.

## 1. Dependencies and tools (verified where stated)

### Toolchain

| Tool | Version | Status |
|---|---|---|
| Flutter / Dart | 3.50 / 3.14 | verified (docs.flutter.dev) |
| JDK | 17+ | verified |
| Android Gradle Plugin | min 9.1.1, Flutter template 9.3.1, 9.5.0 newest documented | verified |
| Gradle | 9.5.0 (AGP 9.3), 9.6.0 (AGP 9.4/9.5) | verified |
| Kotlin | 2.4.10 min if applied, template 2.4.20 | verified |
| Jetpack Compose BOM | 2026.12.00 | verified earlier today |
| androidx.window (WindowManager) | 1.5.0 stable | verified |
| Compose Material 3 Adaptive | 1.2 (was RC in the Oct 2025 post; stable status unverified) | partly verified |
| Xcode / Swift | 27 (27.1 needed for the foldable iPhone layout) / 6.4 | verified |

### Flutter packages: how to add (so you always get the latest)

Do not copy version numbers from old blog posts. Let pub resolve them:

```
flutter pub add flutter_riverpod riverpod_annotation go_router dio
flutter pub add dev:riverpod_generator dev:build_runner dev:custom_lint dev:riverpod_lint dev:mocktail
flutter pub add freezed_annotation json_annotation dev:freezed dev:json_serializable
flutter pub add flutter_secure_storage shared_preferences drift drift_flutter
flutter pub add material_ui cupertino_ui       # only if not already in a 3.50 template
flutter pub outdated
```

| Need | Default choice | Alternatives |
|---|---|---|
| State | `flutter_riverpod` 3.x (3.4.1 seen in July 2026, newer may exist) | bloc |
| Routing | `go_router` | `auto_route` |
| HTTP | `dio` | `http`, `chopper` |
| Local DB | `drift` | `isar` successors, `sqflite` |
| Secure storage | `flutter_secure_storage` | platform channels |
| Models | `freezed` + `json_serializable` or Dart 3 records/patterns | hand-written |
| Tests | `flutter_test`, `mocktail`, `integration_test`, `golden_toolkit` alternatives | patrol |
| Adaptive navigation | built-in `NavigationBar`/`NavigationRail` from `material_ui` | `flutter_adaptive_scaffold` (check it is still maintained) |
| Foldable hinge | Flutter has no stable hinge API in the framework beyond `MediaQuery.displayFeatures`; third-party packages (`dual_screen`, `foldable`) are old (unverified). Prefer fold-agnostic layouts. |

Before adding any package, check pub.dev: last publish within 12 months, verified publisher, supports Dart 3.14 and AGP 9, has Swift Package Manager support for iOS.

### Android native (Kotlin) dependencies

```kotlin
implementation(platform("androidx.compose:compose-bom:2026.12.00"))
implementation("androidx.compose.material3:material3")
implementation("androidx.compose.material3.adaptive:adaptive")
implementation("androidx.compose.material3.adaptive:adaptive-layout")
implementation("androidx.compose.material3.adaptive:adaptive-navigation")
implementation("androidx.compose.material3:material3-adaptive-navigation-suite")
implementation("androidx.window:window:1.5.0")
testImplementation("androidx.window:window-testing:1.5.0")
```
Adaptive libraries version independently of the BOM; check developer.android.com/jetpack/androidx/versions.

### Official resource list

- Flutter: docs.flutter.dev (what's new, breaking changes, adaptive-responsive, large-screens), dart.dev, pub.dev, riverpod.dev
- Android: developer.android.com (Android 17 changes, large screens, Compose adaptive), android-developers.googleblog.com
- Apple: developer.apple.com (release notes, HIG, Upcoming Requirements), swift.org
