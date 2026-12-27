# Test infrastructure: coverage, fixtures, CI gates

Read when: setting up coverage, test tagging/sharding, fixtures and fakes at scale, test data builders, mutation/flaky management, or the test job in CI.
Targets: `flutter test`, `lcov`, Flutter 3.50. Sources: docs.flutter.dev/testing, pub.dev/packages/test (verify flags with `flutter test --help`).

## Commands

| Task | Command |
|---|---|
| All | `flutter test` |
| One file / name | `flutter test test/a_test.dart --plain-name 'shows error'` |
| Tags | `flutter test --tags unit` / `--exclude-tags golden,e2e` |
| Parallel | `flutter test --concurrency=4` (default is CPU count) |
| Shard (CI matrix) | `flutter test --total-shards 4 --shard-index 0` (verify availability) |
| Coverage | `flutter test --coverage` → `coverage/lcov.info` |
| Machine output | `flutter test --reporter github` / `--file-reporter json:report.json` |
| Update goldens | `flutter test --update-goldens` |
| Seed random order | `flutter test --test-randomize-ordering-seed=random` |
| Pure Dart packages | `dart test` |

`dart_test.yaml`:
```yaml
tags:
  golden: { timeout: 2x }
  e2e: {}
timeout: 30s
```

## Coverage

```bash
flutter test --coverage
# drop generated + UI plumbing before measuring
lcov --remove coverage/lcov.info '**/*.g.dart' '**/*.freezed.dart' '**/l10n/**' '**/generated/**' -o coverage/lcov.clean.info
genhtml coverage/lcov.clean.info -o coverage/html
lcov --summary coverage/lcov.clean.info
```
Gate by thresholds per layer, not one global number: domain/data ≥ 80-90 %, presentation lower (widget tests for states). Use `very_good_coverage` action or `codecov`/Coveralls with a diff coverage rule ("new lines ≥ 80 %") (verify tool versions). Include untested files: add a `test/coverage_helper_test.dart` that imports every `lib/` file, else untouched files are invisible.

## Builders and fixtures

```dart
class TodoBuilder {
  String id = 't1'; String title = 'Write tests'; bool done = false;
  TodoBuilder withDone() { done = true; return this; }
  Todo build() => Todo(id: id, title: title, done: done);
}
```
Or `Todo.test()` factories next to the model under `test/helpers/`. JSON fixtures in `test/fixtures/*.json` read with `File('test/fixtures/x.json').readAsStringSync()` (path is relative to package root when running `flutter test`).

In-memory fakes for each repository interface live in `test/helpers/fakes.dart`; keep them behaviour-faithful (return `Result.err` on demand, support streams via `StreamController`). Drift: `NativeDatabase.memory()`. Isar/Hive: temp directory. HTTP: `MockClient`, `dio` adapter that serves fixtures, or `shelf` test server.

## Testing rules by layer

| Layer | Test | Do not |
|---|---|---|
| Domain (pure Dart) | `dart test`, no Flutter import | touch IO |
| Repository | fake data sources; verify mapping, error translation, cache policy | hit network |
| Notifier/ViewModel | container + fakes, assert state sequences | assert widgets |
| Widget | per-state | stub internals of children |
| Router | `GoRouter` with `initialLocation`, guards with fake auth | rely on real login |
| Migration (DB) | open v1 DB file, migrate, assert rows | skip downgrade/upgrade paths |

## Static gates in the same job

```yaml
- run: dart format --output=none --set-exit-if-changed .
- run: flutter analyze --fatal-infos
- run: dart run custom_lint        # if used (riverpod_lint; verify)
- run: flutter test --coverage --reporter github
```
Cache pub; run goldens on Linux only; upload `coverage/`, failures, and JUnit (`--file-reporter json:` + converter, e.g. `junitreport`, verify) as artifacts.

## Flaky and slow tests

| Metric | Action |
|---|---|
| Test >1 s in VM | find real timers/IO; fake them |
| Fails 1 in 20 | tag `flaky`, open issue, fix within a sprint; quarantine job separate from required checks |
| Order dependence | randomized ordering in CI |
| Long suite | shard, or split packages (melos `melos exec -- flutter test`) |

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Coverage 100 % but nothing is covered | only measured imported files | helper test importing all files |
| `lcov` removes everything | glob quoting | quote patterns, check with `--ignore-errors unused` (verify) |
| Mock returns null | missing stub on non-nullable | stub every call; `registerFallbackValue` |
| `MissingPluginException` in unit test | real plugin used | inject wrapper, mock channel |
| Fixtures not found in CI | cwd differs | run from package root; use `Platform.script`-independent paths |

## Checklist

- [ ] Coverage excludes generated code; thresholds per layer
- [ ] Fakes for every repository interface, shared helpers
- [ ] Format, analyze, tests are required checks; goldens tagged
- [ ] Flaky tests tracked, never retried silently
