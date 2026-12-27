---
name: mobile-setup
description: Use when creating a new Flutter or native mobile project: toolchain check, lints, flavors, l10n, CI, dependency rationale and a verified baseline.
---

# New Project Setup

Goal: a reproducible foundation with no unnecessary dependencies.

## 1. Clarify once

Platforms and min OS, app name and package/bundle ID, state management (default Riverpod 3), routing, backend/auth, flavors, languages.

## 2. Verify toolchain

`flutter --version` (baseline 3.50 / Dart 3.14), `flutter doctor -v`, JDK 17+, Android SDK 36/37, Xcode 27 on Mac. See `flutter-dart/references/versions.md` for Android build-tool minimums.

## 3. Create

```
flutter create --org com.example --platforms=android,ios <app_name>
```
Native: Android Studio Compose template (compileSdk 37, target per Play rules); Xcode App template (SwiftUI, Swift 6, scene lifecycle). Never change published app IDs without a migration plan.

## 4. Foundation (one commit each)

1. Lints (`.ai/templates/analysis_options.example.yaml` (if present)), formatter, `.gitignore` for secrets and build output, commit `pubspec.lock`.
2. Feature-first folders (see `mobile-architecture`): `app/`, `core/`, `features/<name>/{presentation,data,domain?}`.
3. Theme and design tokens, light and dark, adaptive shell (see `mobile-ui`).
4. Routing skeleton with auth redirect hook; DI and state root (`ProviderScope`).
5. Typed `Result`/failure model, logger without PII.
6. Environment config: `--dart-define-from-file`; flavors. Defines are not secret storage.
7. Localization (ARB / strings.xml / String Catalog) and accessibility defaults.
8. CI: format, analyze, test, build. Pin Flutter, JDK, Xcode versions.
9. README, CHANGELOG, `.env.example` placeholders, `docs/adr/` for decisions.
10. Add only justified packages; see the dependency rule in AGENTS.md. Details in the references below.

## 5. Verify and report

App launches on Android emulator and iOS simulator; `flutter analyze` and `flutter test` pass (include one sample test); CI green. Report versions, structure, and decisions needing confirmation.

## References

| File | Read when |
|---|---|
| `references/project-setup.md` | environment discovery, create command, dependencies, baseline repo files |
| `references/bootstrap-and-config.md` | main/bootstrap, dart-define config, flavors, splash/icons, build metadata |
| `references/ci-github-actions.md` | CI workflow, caching, pinning, test matrix, signing hand-off |
