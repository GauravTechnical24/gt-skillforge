---
name: flutter-dart
description: Use for Flutter or Dart code: widgets, Riverpod, routing, Dart 3 features, lints, build flavors, Flutter 3.50 migration (material_ui, AGP 9, SPM).
---

# Flutter and Dart (baseline Flutter 3.50 / Dart 3.14, checked 2026-12-21)

Always confirm the project's actual versions (`flutter --version`, `pubspec.lock`) before applying version-specific advice.

## Must-know for 3.50

- Bundled Material/Cupertino are deprecated: use `material_ui` / `cupertino_ui` (`dart fix --apply --code=migrate_design_widgets`).
- Android builds: AGP ≥9.1.1, Gradle ≥9.3.1, KGP ≥2.4.10, JDK 17. iOS min 15; UIScene lifecycle required; Swift Package Manager default; Impeller default.
- Native interop (FFIgen, JNIgen, Pigeon) is stable. `dart migrate` exists in Dart 3.14.

## Rules

- `const` everywhere possible; extract widget classes (not helper methods); `build()` pure (no I/O, no provider creation, no listener registration).
- `context.mounted` after every `await` before using context. Dispose controllers, nodes, subscriptions, timers.
- Riverpod: `ref.watch` in build, `ref.read` in callbacks, `ref.listen` for side effects, `select` to narrow rebuilds, `ProviderContainer(overrides:)` in tests.
- Dart 3: sealed classes + exhaustive `switch` for state/failure; records for small tuples; patterns instead of `!`; no `dynamic` beyond JSON boundary.
- Heavy compute: `Isolate.run`. Do not weaken `analysis_options.yaml` to pass; do not hand-edit generated files (`*.g.dart`, `*.freezed.dart`).
- Add dependencies with `flutter pub add` (never hand-type versions from memory), then read the resolved version in `pubspec.lock`.
- No secrets via `--dart-define`; they are extractable.

## Commands

```
flutter pub get
dart format --output=none --set-exit-if-changed .
flutter analyze
flutter test
dart run build_runner build --delete-conflicting-outputs
```

## References

| File | Read when |
|---|---|
| `references/versions.md` | toolchain table, Android/iOS minimums, release history |
| `references/details.md` | Riverpod, Dart 3 and build details |
| `references/dependencies.md` | package defaults and how to add them |
| `references/cheatsheet.md` | command cheatsheet |
| `references/widget-patterns.md` | writing/reviewing widgets, keys, slivers, rebuild control |
| `references/codegen-and-lints.md` | build_runner, freezed/json, analysis_options, CI gates |
| `references/migration-3-50.md` | upgrading to Flutter 3.50 (material_ui, AGP 9, UIScene, SwiftPM) |
