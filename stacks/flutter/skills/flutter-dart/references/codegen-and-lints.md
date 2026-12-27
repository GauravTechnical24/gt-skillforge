# Code generation, lints and formatting

Read when: setting up build_runner/freezed/json_serializable/Riverpod generators, tuning `analysis_options.yaml`, or fixing generator conflicts in CI.
Targets: Dart 3.14, build_runner, freezed 3.x, json_serializable, riverpod_generator, flutter_lints/lints (verify versions via `flutter pub add`).

## Packages

```
flutter pub add freezed_annotation json_annotation riverpod_annotation
flutter pub add dev:build_runner dev:freezed dev:json_serializable dev:riverpod_generator dev:custom_lint dev:riverpod_lint
```
| Generator | Use | Skip when |
|---|---|---|
| freezed | unions/sealed + copyWith + equality | simple data: Dart records or hand `==` |
| json_serializable | DTO `fromJson/toJson` | tiny models: manual |
| riverpod_generator | `@riverpod` providers | team prefers manual providers |
| drift_dev | database | n/a |
| go_router_builder | typed routes | few routes |
| flutter gen-l10n | ARB (separate tool) | n/a |
Dart macros are not available as a stable replacement (verify status before dropping codegen).

## Model template (freezed 3.x style, verify)

```dart
import 'package:freezed_annotation/freezed_annotation.dart';
part 'note.freezed.dart';
part 'note.g.dart';

@freezed
abstract class Note with _$Note {
  const factory Note({required String id, required String title, @Default(false) bool done}) = _Note;
  factory Note.fromJson(Map<String, dynamic> json) => _$NoteFromJson(json);
}

@freezed
sealed class LoadState with _$LoadState {
  const factory LoadState.loading() = Loading;
  const factory LoadState.data(List<Note> items) = Data;
  const factory LoadState.error(Object error) = Failed;
}
```
Freezed 3 requires `abstract` (single constructor) or `sealed` (unions) class modifiers; `fromJson` only where needed.

## build.yaml

```yaml
targets:
  $default:
    builders:
      json_serializable:
        options: { field_rename: snake, explicit_to_json: true, checked: true }
      freezed:
        options: { map: false, when: false }       # pattern matching replaces map/when (verify option names)
    sources: [lib/**, test/**, pubspec.yaml]       # keep narrow for speed
```

## Commands

```
dart run build_runner build --delete-conflicting-outputs
dart run build_runner watch --delete-conflicting-outputs
dart run build_runner clean
```
Rules: commit generated files only if the repo already does (consistent choice); otherwise generate in CI before analyze/test. Add `*.g.dart`, `*.freezed.dart` to coverage ignores and `analyzer: exclude`. Never hand-edit.
Slow builds: scope `generate_for`, use `watch`, split packages (`packages/api_client`), avoid giant libraries.

## analysis_options.yaml

```yaml
include: package:flutter_lints/flutter.yaml       # or package:lints/recommended.yaml; very_good_analysis for strict
analyzer:
  language: { strict-casts: true, strict-inference: true, strict-raw-types: true }
  exclude: ['**/*.g.dart', '**/*.freezed.dart', 'lib/l10n/**', 'lib/firebase_options*.dart']
  errors:
    invalid_annotation_target: ignore            # freezed + json_serializable annotation noise
    missing_required_param: error
    missing_return: error
linter:
  rules:
    prefer_const_constructors: true
    prefer_const_literals_to_create_immutables: true
    always_declare_return_types: true
    avoid_print: true
    unawaited_futures: true
    use_build_context_synchronously: true
    require_trailing_commas: true
    avoid_dynamic_calls: true
    prefer_final_locals: true
    directives_ordering: true
    cancel_subscriptions: true
    close_sinks: true
    only_throw_errors: true
```
Plugins (riverpod_lint, custom_lint) are configured in the analyzer `plugins:` section or via `custom_lint` per their README (verify: the analyzer plugin system changed). Enforce architecture imports (features must not import other features' `data/`) with `import_lint`/custom lint or a CI script `grep`.

## Formatting

`dart format --set-exit-if-changed .` in CI; trailing commas drive layout (3.7+ style formatter, set `formatter: page_width: 100` in analysis options if the team wants, verify). Do not format generated files.

## Fix tooling

```
dart fix --dry-run
dart fix --apply
dart fix --apply --code=migrate_design_widgets      # Flutter 3.50 Material/Cupertino migration
```
Never silence with blanket `// ignore_for_file`; justify local `// ignore: rule` with a reason comment.

## CI snippet

```
flutter pub get
dart run build_runner build --delete-conflicting-outputs
dart format --output=none --set-exit-if-changed .
flutter analyze --fatal-infos
flutter test --coverage
git diff --exit-code          # catches stale committed generated files
```

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| "Conflicting outputs" | stale `.g.dart` | `--delete-conflicting-outputs` |
| Generator silently produces nothing | missing `part` line or wrong filename | match `part 'x.g.dart'` |
| Version solving failed | analyzer pins between generators | upgrade all generators together; `flutter pub upgrade --major-versions` |
| Analyzer slow | huge generated files linted | `exclude` |
| freezed error "abstract" | freezed 3 migration | add `abstract`/`sealed` modifier |
| json null cast at runtime | `checked: false`, nullable mismatch | `checked: true`, tolerant types |
| Lints differ locally/CI | different SDK | pin Flutter via FVM/`.fvmrc`/CI setup |

## Checklist

- [ ] One lint baseline; strict modes on; generated files excluded
- [ ] Generators upgraded together; build runs in CI
- [ ] No hand edits to generated code; consistent commit policy
- [ ] `flutter analyze --fatal-infos` clean
