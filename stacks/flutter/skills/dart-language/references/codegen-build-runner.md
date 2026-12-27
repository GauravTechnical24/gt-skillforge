# Code generation: build_runner, freezed, json_serializable

Read when: adding/fixing generated models, `*.g.dart`/`*.freezed.dart` conflicts, slow or failing `build_runner`, or choosing between codegen and hand-written code.
Targets: build_runner, freezed 3.x, json_serializable 6.x, json_annotation (versions: verify with `flutter pub add`). Macros are paused, so codegen stays the standard. Sources: pub.dev changelogs (verify), dart.dev/tools/build_runner.

## Decision

| Need | Choose |
|---|---|
| Few small models | Hand-written immutable classes or records; no codegen |
| JSON to/from, many models | `json_serializable` (+ `json_annotation`) |
| Immutable unions/copyWith/equality | `freezed` (3.x: classes need `sealed`/`abstract` modifiers per docs, verify) |
| Equality only | records, `equatable`, or `==` by hand |
| DI/providers | riverpod_generator (see the state skill) |
| API clients | openapi generator / retrofit (see networking skill) |

## Setup

```yaml
dependencies:
  json_annotation: any   # use `flutter pub add json_annotation`
  freezed_annotation: any
dev_dependencies:
  build_runner: any
  json_serializable: any
  freezed: any
```
(Replace `any` by running `flutter pub add`/`dart pub add`; never commit `any`.)

```dart
import 'package:freezed_annotation/freezed_annotation.dart';
part 'todo.freezed.dart';
part 'todo.g.dart';

@freezed
abstract class Todo with _$Todo {           // freezed 3: `abstract` for plain models, `sealed` for unions (verify)
  const factory Todo({
    required String id,
    required String title,
    @Default(false) bool done,
    @JsonKey(name: 'due_at') DateTime? dueAt,
  }) = _Todo;
  factory Todo.fromJson(Map<String, Object?> json) => _$TodoFromJson(json);
}
```

Global JSON options (`build.yaml`):
```yaml
targets:
  $default:
    builders:
      json_serializable:
        options: { explicit_to_json: true, field_rename: snake, include_if_null: false }
      source_gen:combining_builder:
        options: { ignore_for_file: [type=lint] }
```
Scope builders to avoid scanning everything: `generate_for: [lib/**/data/**, lib/**/domain/**]`.

## Commands

| Task | Command |
|---|---|
| One-shot | `dart run build_runner build --delete-conflicting-outputs` |
| Watch | `dart run build_runner watch --delete-conflicting-outputs` |
| Clean | `dart run build_runner clean` |
| Debug a builder | `dart run build_runner build -v` |
| Check CI freshness | run build, then `git diff --exit-code -- '*.g.dart' '*.freezed.dart'` |

## Commit or ignore generated files?

| Choice | When | Cost |
|---|---|---|
| Commit (`*.g.dart`) | Libraries; teams that want PR visibility; fast CI | noisy diffs, merge conflicts (regenerate, never hand-merge) |
| Ignore + generate in CI | Apps with fast generation | every job needs `build_runner`; pin versions in `pubspec.lock` |
Pick one per repo and say it in README. For ignore: add `*.g.dart`, `*.freezed.dart` to `.gitignore` and a CI step before analyze/test.

## Custom JSON

```dart
class UtcDateConverter implements JsonConverter<DateTime, String> {
  const UtcDateConverter();
  @override DateTime fromJson(String j) => DateTime.parse(j).toUtc();
  @override String toJson(DateTime d) => d.toUtc().toIso8601String();
}
```
Unknown enum values: `@JsonKey(unknownEnumValue: Status.unknown)`. Polymorphic JSON: freezed `@Freezed(unionKey: 'type')` with `@FreezedUnionValue('x')` (verify names). Version tolerance: all new API fields nullable or `@Default`.

## Speed and hygiene

- Split by package (melos/workspace) so only changed packages regenerate.
- Avoid importing Flutter in pure-Dart model packages: builders run faster.
- Exclude `test/`, `integration_test/` from generation unless needed.
- Keep generator versions aligned: analyzer constraints are the usual solver conflict; upgrade `build_runner`, `freezed`, `json_serializable`, `riverpod_generator` together.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| `Conflicting outputs` | stale generated files | `--delete-conflicting-outputs` |
| `_$X` / mixin not found | missing `part` line or never generated | add `part`, run build |
| `The part ... is missing` after rename | file renamed | update both `part` directives |
| Nested model serialised as `Instance of` | `explicit_to_json` off | enable it |
| `pub get` solver failure with analyzer | generators out of sync | upgrade together |
| Watch loops forever | generated file in `generate_for` | restrict sources |
| `null` crash from API | required non-null field absent | make nullable or `@Default` |
| Different output on CI | different generator version | commit `pubspec.lock` |

## Checklist

- [ ] Generated-file policy (commit vs ignore) documented
- [ ] CI step verifies generation is up to date
- [ ] `explicit_to_json`, naming policy, unknown-enum handling configured
- [ ] No hand edits in generated files
