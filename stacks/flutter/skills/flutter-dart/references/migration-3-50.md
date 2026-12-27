# Upgrading to Flutter 3.50 / Dart 3.14

Read when: upgrading an older project to Flutter 3.50, fixing build failures after an upgrade, or planning the material_ui / AGP 9 / SPM migrations.
Sources: docs.flutter.dev/release/whats-new, breaking-changes pages (checked 2026-12-23). Details not on those pages are marked (verify). Android minimums are in `versions.md`.

## Order of work (one commit per step, CI green between)

1. Branch; `git status` clean; record `flutter --version`, `pubspec.lock`.
2. Upgrade through stable releases if jumping many versions (3.38 → 3.41 → 3.44 → 3.47 → 3.50); read breaking changes for each.
3. `flutter upgrade`; `flutter pub upgrade --major-versions` in small groups (state, networking, firebase, generators); fix each group.
4. `dart fix --apply`, then `dart fix --apply --code=migrate_design_widgets`.
5. Android toolchain (AGP 9.x, Gradle 9.x, KGP, JDK 17).
6. iOS/macOS (UIScene lifecycle, SwiftPM, min iOS 15).
7. Re-run `flutter analyze`, tests, golden updates (review diffs), integration tests on devices.
8. Release candidate build both platforms; smoke test.

## Material/Cupertino → material_ui/cupertino_ui

```
flutter pub add material_ui cupertino_ui
dart fix --apply --code=migrate_design_widgets
flutter analyze
```
- Imports from bundled libraries are deprecated; the fix rewrites them. A compatibility bridge (`MaterialUiCompatibilityBridge`) is documented for gradual migration.
- Third-party UI packages must support the new libraries; check each changelog or pin until updated; go_router 18 already requires Flutter ≥3.44 and uses the new packages.
- Update tests/goldens; theme class names (`CardThemeData`, `DialogThemeData`, `TabBarThemeData`) and `WidgetState*` replacements must already be in place.

## Android

| Item | Action |
|---|---|
| AGP ≥9.1.1 (template 9.3.1), Gradle ≥9.3.1 (template 9.5.0), KGP ≥2.4.10 if applied, JDK 17 | update `settings.gradle(.kts)`, `gradle-wrapper.properties`, `build.gradle(.kts)` |
| AGP 9 built-in Kotlin / DSL changes | migrate deprecated DSL (`kotlinOptions`, `packagingOptions` etc.): follow AGP 9 release notes (verify) |
| compileSdk 37 allowed; targetSdk per Play policy (36 required since 2026-08-31) | bump deliberately; test behavior changes |
| Plugin compatibility | upgrade plugins that apply old Gradle APIs; check issues for "AGP 9" |
| Back gesture | `android:enableOnBackInvokedCallback="true"`; replace `WillPopScope` with `PopScope` |
Android 17 / targetSdk 37 behaviors: orientation/resizability locks ignored ≥600dp (see adaptive skill). Use the Android native reference for Gradle details.

## iOS / macOS

- Minimum iOS 15 / macOS 12.
- UIScene lifecycle is required: migrate `AppDelegate`/`SceneDelegate` per Flutter's guide; plugins needing the old lifecycle must be updated.
- Swift Package Manager is the default; migrate plugins (`flutter config --enable-swift-package-manager` when still opt-in on older SDKs); keep CocoaPods only for plugins without SPM support (verify per plugin).
- Xcode 27 for iOS 27 SDK; check Info.plist, privacy manifests, deployment target in `ios/Runner.xcodeproj` and `Podfile`.

## Dart 3.14 notes

- Dot shorthands (3.10), primary constructors (3.13, verify syntax/enable flags), `dart migrate` helper exists in 3.14 (verify scope; it is not the old null-safety tool).
- Set `environment: sdk: ^3.14.0` and `flutter: ">=3.50.0"` in pubspec only when requiring them.
- Run `dart pub outdated --mode=null-safety` is obsolete; use `flutter pub outdated`.

## Riverpod / package upgrades commonly bundled

| Package | Notes |
|---|---|
| flutter_riverpod 2→3 | see the state skill migration checklist |
| go_router 14→18 | check `redirect`, shell route notifications (observers fire by default since 17), `onException`/`onEnter` |
| freezed 2→3 | `abstract`/`sealed` modifiers, no `map/when` generation by default (verify) |
| firebase_* | upgrade as a set via FlutterFire; AGP 9 compatibility |
| google_sign_in 6→7 | API redesign (verify) |
| flutter_local_notifications | recent majors changed init signatures (verify) |

## Verification matrix

| Area | Check |
|---|---|
| Build | `flutter build apk --debug`, `appbundle --release`, `ios --no-codesign` |
| Static | `flutter analyze --fatal-infos` |
| Tests | unit, widget, golden diff review, integration on one Android + one iOS device |
| Runtime | launch, login, deep link, push, camera/permissions, rotation/fold |
| Size/perf | compare `--analyze-size` and startup before/after |

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| `Could not resolve` Gradle plugin errors | old KGP/AGP | align versions with template |
| Plugin build fails with AGP 9 | plugin uses removed APIs | bump plugin / patch via fork temporarily |
| Many `deprecated_member_use` after dart fix | partial migration | rerun fix; fix third-party packages |
| iOS launches black screen | UIScene migration incomplete | follow lifecycle guide |
| Goldens all differ | rendering/font changes | regenerate after review |
| `pub get` solver conflict | analyzer constraints among generators | upgrade generators together |

## Checklist

- [ ] Migration done in ordered, separately committed steps
- [ ] No bundled Material/Cupertino imports remain
- [ ] AGP/Gradle/KGP/JDK and iOS settings at supported versions
- [ ] CI pins Flutter version; release builds smoke-tested on devices
