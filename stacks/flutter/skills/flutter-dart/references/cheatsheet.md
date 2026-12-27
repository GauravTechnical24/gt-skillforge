# Flutter Cheatsheet

Read when: daily Flutter/Dart commands and flags.

## Daily commands

```
flutter doctor -v                      # toolchain health (shows JDK, Xcode, Android SDK)
flutter pub get | upgrade | outdated
flutter run --flavor dev --dart-define-from-file=env/dev.json
flutter run --profile                  # perf measurement
flutter analyze
dart format .
flutter test [--coverage]
flutter test integration_test -d <id>
flutter build appbundle --release --obfuscate --split-debug-info=build/symbols
flutter build ipa --release --obfuscate --split-debug-info=build/symbols
flutter build apk --analyze-size
flutter symbolize -i crash.txt -d build/symbols
flutter widget-preview start           # Widget Previews (stable since 3.47)
flutter clean && flutter pub get
```

## Project skeleton (feature-first)

```
lib/
  main.dart
  app/            app widget, router, theme
  core/           network, storage, errors, utils, l10n
  features/<feature>/{presentation,domain,data}
test/             mirrors lib/
integration_test/
```

## pubspec constraints (Dec 2026 baseline)

```yaml
environment:
  sdk: ^3.14.0       # or lower bound you actually need
  flutter: ">=3.50.0"
```

## Riverpod 3 snippets

```dart
final repoProvider = Provider<Repo>((ref) => RepoImpl(ref.watch(dioProvider)));

class Todos extends AsyncNotifier<List<Todo>> {
  @override
  Future<List<Todo>> build() => ref.watch(repoProvider).fetch();
  Future<void> add(Todo t) async {
    state = await AsyncValue.guard(() async {
      await ref.read(repoProvider).add(t);
      return ref.read(repoProvider).fetch();
    });
  }
}
final todosProvider = AsyncNotifierProvider<Todos, List<Todo>>(Todos.new);

// UI
final async = ref.watch(todosProvider);
return switch (async) {
  AsyncData(:final value) => TodoList(value),
  AsyncError(:final error) => ErrorView(error),
  _ => const Loading(),
};
```

## Migration: bundled → standalone design libraries

```
flutter upgrade
dart fix --apply --code=migrate_design_widgets
flutter pub get && flutter analyze && flutter test
```
Imports change from `package:flutter/material.dart` to `package:material_ui/material_ui.dart` (and `cupertino_ui`). Use `MaterialUiCompatibilityBridge` for partial migration.

## Common errors

| Error | Cause | Fix |
|---|---|---|
| Android Gradle plugin version below minimum | Flutter 3.50 needs AGP ≥ 9.1.1 | Update `settings.gradle.kts` plugins + Gradle wrapper (9.3.1+/9.5.0) |
| Unsupported class file major version | JDK/Gradle mismatch | `flutter config --jdk-dir <JDK17+>` |
| Plugin fails with AGP 9 | Plugin not on built-in Kotlin | Update plugin; check `android.builtInKotlin` |
| iOS app won't launch (iOS 27 SDK) | No UIScene lifecycle | Follow Flutter UIScene migration guide |
| `setState() called after dispose()` | async gap | check `mounted` / cancel work |
| RenderFlex overflow | unconstrained Row/Column child | `Expanded`/`Flexible`/scroll |
