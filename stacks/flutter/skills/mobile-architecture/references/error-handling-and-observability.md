# Error handling, logging and observability

Read when: designing the failure model, global error hooks, crash reporting, logging, analytics boundaries, or user-facing error mapping.
Targets: Flutter 3.50, Dart 3.14, `logging` package, Sentry or Firebase Crashlytics (verify SDK setup per docs). Privacy and security specifics: see the security skill.

## Layers of error handling

| Layer | Responsibility |
|---|---|
| Service | throw raw exceptions |
| Repository | catch, map to typed `Failure`, rethrow/return `Result` |
| Controller | hold `AsyncValue`/state with failure; decide retry; never swallow |
| UI | map `Failure` to localized message + action (retry, login, settings) |
| Global hooks | unexpected errors → log + crash report + friendly fallback |

## Failure type

One sealed hierarchy in `core/errors` (see the networking skill for HTTP mapping): `Network, Timeout, Unauthorized, Forbidden, NotFound, Conflict, RateLimited, Validation(fields), Server, Cancelled, Parse, Storage, Permission, Unknown`. Each has a stable `code` for analytics/localization, never user-visible English text.

```dart
extension FailureMessage on Failure {
  String message(AppLocalizations l) => switch (this) {
    NetworkFailure() => l.errorOffline,
    TimeoutFailure() => l.errorTimeout,
    UnauthorizedFailure() => l.errorSessionExpired,
    ValidationFailure() => l.errorCheckFields,
    RateLimitedFailure() => l.errorTooManyRequests,
    _ => l.errorGeneric,
  };
  bool get retryable => this is NetworkFailure || this is TimeoutFailure || (this is ServerFailure);
}
```
Exceptions vs Result: Riverpod `AsyncValue` + thrown `Failure` is enough for most apps; use a `Result<T>` (sealed `Ok/Err`) in domain code that composes many fallible steps. Do not mix both in one layer.

## Global hooks (bootstrap)

```dart
Future<void> bootstrap(Config config) async {
  WidgetsFlutterBinding.ensureInitialized();
  await initLogging(config);
  FlutterError.onError = (details) {
    FlutterError.presentError(details);                      // keep console output in debug
    crash.recordFlutterError(details);
  };
  PlatformDispatcher.instance.onError = (error, stack) {     // async errors outside Flutter zone
    crash.recordError(error, stack, fatal: true);
    return true;
  };
  Isolate.current.addErrorListener(RawReceivePort((pair) {
    final [error, stack] = pair as List; crash.recordError(error, StackTrace.fromString('$stack'), fatal: true);
  }).sendPort);
  ErrorWidget.builder = (d) => kReleaseMode ? const FriendlyErrorBox() : ErrorWidget(d.exception);
  runApp(ProviderScope(overrides: config.overrides, observers: [AppObserver()], child: const App()));
}
```
`runZonedGuarded` is no longer required when `PlatformDispatcher.onError` is set (Flutter ≥3.3); keep only if third-party code needs it. Initialize crash SDK before `runApp`; gate on user consent where required.

## Logging

```dart
Future<void> initLogging(Config c) async {
  Logger.root.level = c.isProd ? Level.INFO : Level.ALL;
  Logger.root.onRecord.listen((r) {
    if (!kReleaseMode) debugPrint('${r.level.name} ${r.loggerName}: ${r.message}');
    if (r.level >= Level.WARNING) crash.breadcrumb(r.loggerName, r.message);
    if (r.error != null && r.level >= Level.SEVERE) crash.recordError(r.error!, r.stackTrace);
  });
}
final log = Logger('notes');
```
Rules: no `print`; levels used meaningfully (FINE debug, INFO lifecycle, WARNING recoverable, SEVERE bug); never log tokens, passwords, full request bodies, emails, phone numbers; use ids; add `userId` hash and app version as crash-report context; rate-limit noisy logs.

## Crash reporting

| Choice | Notes |
|---|---|
| Sentry (`sentry_flutter`) | breadcrumbs, performance, release health, source maps/symbols upload |
| Firebase Crashlytics | tight Firebase integration, free; symbol upload for Android/iOS |
Both: upload symbols/mapping files in CI (`--split-debug-info` + `--obfuscate` requires symbols), tag release/flavor, set user id (non-PII), attach breadcrumbs from router observer and provider failures, test with a deliberate crash in staging. Dedup noisy errors; ignore cancellations and expected `Failure`s (they are states, not crashes).

## Analytics boundary

`AnalyticsService` interface in `core`, vendor impl behind it; events named in a typed enum with parameter classes; no PII; consent gating; screen events from router observer; debug flavor logs events to console instead of sending.

## Riverpod observer

```dart
final class AppObserver extends ProviderObserver {
  @override
  void providerDidFail(ProviderObserverContext c, Object error, StackTrace st) {
    if (error is Failure && error is! UnknownFailure) return;       // expected states
    crash.recordError(error, st, reason: 'provider ${c.provider.name ?? c.provider.runtimeType}');
  }
}
```
(Signature per Riverpod 3; verify.)

## UI patterns

| Case | UI |
|---|---|
| Initial load fails | full-screen error + retry (keep app bar) |
| Refresh fails with cached data | keep data, snackbar/banner with retry |
| Action fails (submit) | inline field errors or snackbar; keep input |
| Unauthorized | route to login via auth state, not per-screen handling |
| Offline | persistent subtle banner; actions queue |
| Unknown | friendly message + "Report" with error id (crash event id) |
SnackBars via `ScaffoldMessenger` from `ref.listen` in the screen, not from controllers.

## Testing errors

Each repository: table-driven test mapping every raw exception/status to a `Failure`. Controllers: failure states. Widgets: `ErrorView` shows localized message and retry triggers reload. Global hooks: unit test the handler functions with a fake crash reporter.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Errors vanish | `catch (_) {}` | map or rethrow; log |
| Crash dashboard full of network errors | reporting expected failures | filter |
| Unreadable stack traces | obfuscation without symbols | upload symbols per build |
| Raw exception text shown | UI prints `error.toString()` | `Failure.message(l10n)` |
| PII in logs | logging DTOs | log ids only |
| Duplicate reports | both FlutterError and zone handler record same error | single path |

## Checklist

- [ ] Sealed Failure; mapped once at repository
- [ ] FlutterError + PlatformDispatcher + isolate hooks installed; consent respected
- [ ] Symbols uploaded in release CI
- [ ] No PII/secrets in logs
- [ ] Every UI state for errors designed and localized
