# Flutter 3.50 / Dart 3.14 details (snapshot 2026-12-21)

Read when: Riverpod, Dart 3 and build details for Flutter 3.50.

# Flutter Development (baseline: Flutter 3.50)

## What changed recently (know this)

- **Material and Cupertino are standalone packages.** `material_ui` and `cupertino_ui` replace the bundled libraries, which are deprecated in 3.50 (not removed). New `flutter create` projects use `package:material_ui`. Migrate with `dart fix --apply --code=migrate_design_widgets`. For gradual migration, `MaterialUiCompatibilityBridge` exists. Localizations: `GlobalMaterialLocalizations.delegates`.
- **Android builds require AGP 9.1.1+** (template default 9.3.1), Gradle 9.3.1+ (default 9.5.0), JDK 17+, KGP 2.4.10+ if applied. Plugins must move to built-in Kotlin.
- **iOS minimum is 15, macOS 12** (since 3.47). UIScene lifecycle is mandatory. Swift Package Manager is the default for iOS/macOS.
- **Impeller** is the default renderer on iOS, Android (10+) and, since 3.47, desktop. Skia is gone on Android 10+.
- **Native interop is stable:** FFIgen/JNIgen let Dart call platform APIs directly; Pigeon for typed channels.
- **Widget Previews** are stable. **`dart migrate`** (Dart 3.14) upgrades code across SDK versions.
- Hybrid Composition++ for Android platform views is in beta/opt-in.

Always confirm against `docs.flutter.dev/release/breaking-changes` for the target version.

## Project conventions

- `analysis_options.yaml` with `flutter_lints` (or `very_good_analysis`). Do not weaken rules to pass.
- Format with `dart format`. Dart 3.13+ formatter style applies when the package language version is 3.13+.
- Use `const` aggressively. Extract widgets into classes, not helper methods, to scope rebuilds.
- Keep `build()` pure: no I/O, no provider creation, no `setState` loops.

## Riverpod 3 essentials

```dart
@riverpod
class CartNotifier extends _$CartNotifier {
  @override
  List<CartItem> build() => const [];
  void add(CartItem i) => state = [...state, i];
}
```
- `ref.watch` in `build`, `ref.read` in event handlers, `ref.listen` for side effects.
- Async data: `AsyncNotifier`/`FutureProvider`; render with `.when` or pattern matching.
- Providers are auto-disposed by default with codegen; use `keepAlive` deliberately.
- Failed providers retry by default in Riverpod 3; configure `retry` if it hurts.
- Test with `ProviderContainer(overrides: [...])`.

## Dart 3 features to use

Records, patterns, sealed classes, switch expressions, dot shorthands (`.center`), private named parameters, primary constructors (Dart 3.13+, set `sdk: ^3.13.0` or higher). See the `dart-development` skill.

## Async and lifecycle

- Check `context.mounted` after `await` before using context.
- Dispose controllers, focus nodes, animation controllers, subscriptions, timers.
- Long work: `compute`/`Isolate.run`. Never block the UI isolate.

## Platform integration

- Prefer an existing maintained plugin. Check pub.dev points, publisher, last release, Flutter/Dart constraints and AGP 9/SPM support.
- Custom native code: Pigeon for channels, FFIgen/JNIgen for direct calls. See `/native-integration`.
- Platform views are costly; justify them.

## Build and flavors

- Flavors via `--flavor` + `--dart-define-from-file=env/prod.json`. Never put secrets in dart-define for client apps; they are extractable.
- Release: `flutter build appbundle --release --obfuscate --split-debug-info=build/symbols`; keep symbols for crash deobfuscation.
- Web: `flutter build web --release --wasm` is supported; migrate from `dart:html` to `package:web`.

## Commands you will run

```
flutter pub get
dart format --output=none --set-exit-if-changed .
flutter analyze
flutter test
flutter test integration_test
flutter doctor -v
```

---

# Dart Development (baseline: Dart 3.14, released Nov 11, 2026)

## Release cadence

- Dart ships a stable roughly every 3 months with Flutter. Only the latest stable is supported.
- Language features are gated by the package's SDK constraint lower bound: `environment: sdk: ^3.13.0` enables 3.13 features.
- Dart 3.14 adds `dart migrate` (updates SDK constraints, prepares code, optional cleanup with `--step=cleanup|all`; try `dart migrate --dry-run` first). Also hardware SIMD in Wasm and a standalone Wasm output.
- Dart 3.15 is in development (type promotion of `this`, stricter multi-clause `show/hide` imports). Do not rely on it.

## Features to use

| Feature | Since | Example |
|---|---|---|
| Records | 3.0 | `(String name, int age) user = ('A', 3);` |
| Patterns, switch expressions | 3.0 | `final label = switch (s) { Loading() => '...', Data(:final v) => '$v' };` |
| Sealed classes | 3.0 | exhaustive `switch` over states/failures |
| Extension types | 3.3 | zero-cost wrappers for IDs |
| Dot shorthands | 3.10 | `mainAxisAlignment: .center` |
| Private named parameters | 3.12 | `Foo({required this._x})` |
| Primary constructors | 3.13 | `class Point(final int x, final int y);` |

## Style rules

- Prefer `final`; avoid `var` for public API. Prefer expression-bodied members when one line.
- Types on public APIs; inference inside bodies.
- Use sealed classes + exhaustive switch for state and error unions instead of nullable flags.
- No `dynamic` unless decoding JSON at the boundary; convert immediately to typed models.
- Avoid `!` unless a preceding check proves non-null; prefer patterns (`if (x case final v?)`).
- Names: `lowerCamelCase` members, `UpperCamelCase` types, `snake_case` files, `_private` library-private.

## Async

- `Future`/`async` for one-shot; `Stream` for sequences. Cancel subscriptions.
- Always `await` or `unawaited(...)` explicitly (lint `unawaited_futures`).
- CPU-bound: `Isolate.run(() => ...)`.
- Do not use `Future.delayed` for synchronization in tests; use fake timers (`fake_async`).

## Serialization

- `json_serializable` or `freezed`+`json_serializable`, or hand-written `fromJson` with patterns. Keep DTOs in the data layer; map to domain entities.
- Verify generated files are regenerated: `dart run build_runner build --delete-conflicting-outputs`.

## Errors

- Throw typed exceptions in data layer; convert to `Failure` sealed type at repository boundary.
- Never `catch (e) {}` silently. Use `on SpecificException catch (e, st)` and rethrow or report.

## Native interop

- FFI: `ffigen`/`jnigen` generate bindings. Build hooks (`dart build`/`hook/build.dart`) compile and bundle native code.
- Prefer these over hand-rolled platform channels for new bindings.

## Checks

```
dart format .
dart analyze --fatal-infos
dart test
dart pub outdated
```
