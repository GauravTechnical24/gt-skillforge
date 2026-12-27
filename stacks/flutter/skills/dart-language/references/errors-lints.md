# Errors, Result, lints

Read when: designing error handling (Result, exceptions), configuring analyzer lints, or fixing analyzer noise. Targets: Dart 3.14, `lints`/`flutter_lints` (verify current include names).

## err-typed-failures — HIGH
```dart
sealed class AppFailure { const AppFailure(); }
final class Offline extends AppFailure { const Offline(); }
final class Unauthorized extends AppFailure { const Unauthorized(); }
final class Server extends AppFailure { const Server(this.code); final int code; }
final class Unexpected extends AppFailure { const Unexpected(this.cause); final Object cause; }

sealed class Result<T> { const Result(); }
final class Ok<T> extends Result<T> { const Ok(this.value); final T value; }
final class Err<T> extends Result<T> { const Err(this.failure); final AppFailure failure; }
```
Repositories catch transport exceptions (`DioException`, `SocketException`, `FormatException`) and return `Err`. UI switches over `Result`. If the project already uses `AsyncValue`/`fpdart`/`result_dart`, follow it instead.

## err-never-swallow — CRITICAL
Incorrect: `catch (_) {}` or `catch (e) { print(e); }`.
Correct: catch the narrowest type, log with stack, rethrow or map:
```dart
try { await api.save(x); }
on SocketException { return const Err(Offline()); }
catch (e, st) { log.severe('save failed', e, st); return Err(Unexpected(e)); }
```
Use `Error.throwWithStackTrace` to keep the original trace when wrapping.

## err-error-vs-exception — MEDIUM
`Exception` = expected, recoverable (network, validation). `Error` = programmer bug (`StateError`, `ArgumentError`); do not catch it to continue.

## err-assert — LOW
`assert` for invariants in debug only; it is stripped in release. Validate untrusted input with real checks.

## lint-baseline — MEDIUM
`analysis_options.yaml`:
```yaml
include: package:flutter_lints/flutter.yaml   # or package:lints/recommended.yaml for pure Dart
analyzer:
  language: { strict-casts: true, strict-inference: true, strict-raw-types: true }
  errors: { missing_return: error, dead_code: warning }
linter:
  rules:
    - avoid_dynamic_calls
    - unawaited_futures
    - prefer_const_constructors
    - prefer_final_locals
    - use_build_context_synchronously
    - cancel_subscriptions
    - close_sinks
```
Never loosen rules to silence a finding; fix the code or add a one-line `// ignore:` with a reason. Generated files are excluded via `analyzer.exclude`.

## lint-format — LOW
`dart format` is the only formatter; do not hand-wrap. Trailing commas drive Flutter-style layout.

## Error flow by layer

| Layer | Does | Never |
|---|---|---|
| Data source | throws transport/parse exceptions | return UI strings |
| Repository | catches, maps to `AppFailure`, returns `Result` (or throws typed `AppException` if the project uses exceptions) | leak `DioException`/DTOs |
| Notifier/ViewModel | turns `Result` into UI state; logs unexpected | `try/catch` around everything |
| UI | renders state, localized message by failure type, retry | show `e.toString()` |
Global hooks (`FlutterError.onError`, `PlatformDispatcher.onError`) report bugs; they are not control flow.

## Mapping helper

```dart
extension ResultX<T> on Result<T> {
  R fold<R>(R Function(T) ok, R Function(AppFailure) err) => switch (this) { Ok(:final value) => ok(value), Err(:final failure) => err(failure) };
  Result<R> map<R>(R Function(T) f) => switch (this) { Ok(:final value) => Ok(f(value)), Err(:final failure) => Err(failure) };
}
Future<Result<T>> guard<T>(Future<T> Function() body) async {
  try { return Ok(await body()); }
  on SocketException { return const Err(Offline()); }
  on TimeoutException { return const Err(Offline()); }
  catch (e, st) { log.severe('unexpected', e, st); return Err(Unexpected(e)); }
}
```
Keep one `guard`; add HTTP-status mapping in the networking layer.

## Custom exceptions

```dart
class ParseException implements Exception {
  const ParseException(this.field, [this.cause]);
  final String field; final Object? cause;
  @override String toString() => 'ParseException(field: $field)'; // no raw payload: may contain PII
}
```
Do not put secrets/PII in `toString`: it reaches crash reports. Use `Error.throwWithStackTrace(mapped, original)`. Cleanup with `finally`; do not `return` inside `finally`.

## More lints worth enabling (verify names with `dart analyze`)

`avoid_catches_without_on_clauses` (if the team accepts), `only_throw_errors`, `discarded_futures`, `avoid_print`, `prefer_single_quotes` (style choice), `always_declare_return_types`, `directives_ordering`, `public_member_api_docs` (libraries), `unnecessary_await_in_return`, `use_super_parameters`, `sort_pub_dependencies`, `avoid_relative_lib_imports`, `require_trailing_commas` (check conflict with formatter: Dart 3.7+ tall style handles commas, the lint may be redundant).
Stricter packs: `very_good_analysis`, `flutter_lints` (baseline), `riverpod_lint` via `custom_lint` (verify setup for the current analyzer plugin system: custom_lint may be superseded by analyzer plugins; check each package's README).

## Analyzer plugins and CI

`dart analyze --fatal-infos --fatal-warnings` in CI; baseline legacy projects by fixing in batches (`dart fix --apply`), not with a baseline file of ignores. `// ignore_for_file:` only in generated code. Exclude generated files: `analyzer: exclude: ['**/*.g.dart', '**/*.freezed.dart', 'lib/l10n/**']`.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Errors vanish silently | unawaited future throws | `unawaited_futures` lint, `runZonedGuarded` hooks |
| Stack trace lost after wrap | `throw MyException(e)` | `Error.throwWithStackTrace` |
| UI shows "Instance of 'DioException'" | leaked exception | map in repository |
| Lints disagree with formatter | trailing-comma rules | drop redundant lint |
| New analyzer errors after SDK upgrade | stricter lints/`include` | pin lint package version, fix in a dedicated commit |

## Checklist

- [ ] One failure taxonomy (sealed), one `guard` helper
- [ ] Exceptions carry no PII; stack traces preserved
- [ ] `--fatal-infos` analyzer in CI; ignores justified
