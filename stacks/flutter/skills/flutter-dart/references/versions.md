# Flutter / Dart Reference (snapshot 2026-12-21)

Read when: you need exact toolchain minimums, release history or key package versions.

## Current stable

| Item | Value | Source |
|---|---|---|
| Flutter | **3.50** (released Nov 11, 2026); 3.50.1 patch Nov 20, 2026 | docs.flutter.dev/release/whats-new |
| Dart | **3.14** (Nov 11, 2026). 3.15 in development | dart.dev/guides/whats-new |
| Cadence in 2026 | 3.41 Feb · 3.44 May · 3.47 Aug · 3.50 Nov | Flutter 3.41 blog |

## Release history (recent)

| Flutter | Dart | Date | Highlights |
|---|---|---|---|
| 3.38 | 3.10 | Nov 2025 | Dot shorthands, UIScene lifecycle support, iOS 26/Xcode 26 |
| 3.41 | 3.11 | Feb 2026 | Public release windows, Material/Cupertino decoupling begins, UIScene default |
| 3.44 | 3.12 | May 2026 | Impeller default on Android 10+, Hybrid Composition++ (opt-in), SwiftPM default for iOS/macOS, agent skills, MCP server |
| 3.47 | 3.13 | Aug 2026 | `material_ui`/`cupertino_ui` packages, Impeller default on desktop, Widget Previews stable, iOS min 15 / macOS min 12, primary constructors (Dart 3.13) |
| 3.50 | 3.14 | Nov 2026 | Bundled Material/Cupertino deprecated, native interop stable (FFIgen/JNIgen), AGP 9 required, iOS 27/Xcode 27 support, `dart migrate`, Android intent hardening |

## Flutter 3.50 platform minimums

**Android build tools** (docs.flutter.dev/release/breaking-changes/android-build-tool-minimum-versions)

| Tool | 3.47 min | **3.50 min** | Warns below | Template default |
|---|---|---|---|---|
| AGP | 8.11.1 | **9.1.1** | 9.3.1 | 9.3.1 |
| Gradle | 8.14.0 | **9.3.1** | 9.5.0 | 9.5.0 |
| Kotlin Gradle Plugin (if applied) | 2.2.20 | **2.4.10** | 2.4.20 | 2.4.20 |
| JDK | 17 | 17 | 17 | — |

Flutter 3.50 rejects AGP 10+. AGP 9.1.1+ supports compileSdk 37 (Android 17). AGP 9.3.1 requires Gradle 9.5.0+.

**iOS/macOS:** iOS 15 minimum, macOS 12 minimum (since 3.47). UIScene lifecycle required. Swift Package Manager is the default; Flutter CLI warns on Intel Macs and when SPM is off.

## Key ecosystem packages (verify on pub.dev before pinning)

| Package | Last version seen | Notes |
|---|---|---|
| `flutter_riverpod` | 3.4.1 (Jul 26, 2026; a newer release may exist) | Riverpod 3.0 stable since Sep 2025; legacy providers in `legacy.dart` |
| `material_ui` / `cupertino_ui` | current | replace bundled libraries; `flutter create` uses `material_ui` |
| `flutter_secure_storage`, `go_router`, `dio`, `drift` | check pub.dev | follow repo choices |

## Migration commands

```
flutter upgrade
dart fix --apply --code=migrate_design_widgets     # bundled Material/Cupertino → standalone
dart migrate --dry-run                             # Dart 3.14 SDK migration helper
flutter build web --release --wasm                 # Wasm web build
```

## Official links

- Install: https://docs.flutter.dev/get-started/install
- What's new: https://docs.flutter.dev/release/whats-new
- Release notes: https://docs.flutter.dev/release/release-notes
- Breaking changes: https://docs.flutter.dev/release/breaking-changes
- Release archive: https://docs.flutter.dev/release/archive
- Material/Cupertino migration: https://docs.flutter.dev/release/breaking-changes/material-ui-and-cupertino-ui
- Android build tool minimums: https://docs.flutter.dev/release/breaking-changes/android-build-tool-minimum-versions
- Flutter on latest iOS: https://docs.flutter.dev/platform-integration/ios/ios-latest
- Native interop (FFIgen/JNIgen/Pigeon): https://docs.flutter.dev/interop
- Dart what's new: https://dart.dev/guides/whats-new
- Dart breaking changes: https://dart.dev/resources/breaking-changes
- Dart SDK changelog: https://github.com/dart-lang/sdk/blob/main/CHANGELOG.md
- Riverpod docs: https://riverpod.dev
- pub.dev: https://pub.dev

## Unverified signals (do not rely on)

- A conference social post mentioned a "Flutter 4" teaser dated May 2027. No official announcement was verified. Check flutter.dev/blog.
- The 2026 plan listed a November 3.50 release; a 2027 schedule had not been verified.
