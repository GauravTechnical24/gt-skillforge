# Crash reporting: Crashlytics and Sentry

Read when: integrating or fixing crash reporting, missing/unreadable stack traces, error hooks, PII scrubbing, or choosing a reporter.
Targets: Flutter 3.50; `firebase_core` + `firebase_crashlytics` (FlutterFire, upgrade as a set), `sentry_flutter` + `sentry_dart_plugin` (verify versions and option names on pub.dev). Sources: firebase.google.com/docs/crashlytics/get-started?platform=flutter, docs.sentry.io/platforms/dart/guides/flutter (verify).

## Reporter interface

```dart
abstract interface class ErrorReporter {
  Future<void> init();
  void recordFatal(Object error, StackTrace stack);
  void recordNonFatal(Object error, StackTrace stack, {String? reason, Map<String, Object?> context = const {}});
  void breadcrumb(String message, {String category = 'app', Map<String, Object?> data = const {}});
  void setUser(String? opaqueId);
}
```
Provide `CrashlyticsReporter`, `SentryReporter`, `NoopReporter` (debug/tests). Inject through DI.

## Crashlytics wiring

```dart
Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await Firebase.initializeApp(options: DefaultFirebaseOptions.currentPlatform);
  await FirebaseCrashlytics.instance.setCrashlyticsCollectionEnabled(kReleaseMode && consentGranted);
  FlutterError.onError = FirebaseCrashlytics.instance.recordFlutterFatalError;
  PlatformDispatcher.instance.onError = (e, s) { FirebaseCrashlytics.instance.recordError(e, s, fatal: true); return true; };
  Isolate.current.addErrorListener(RawReceivePort((pair) async {
    final [error, stack] = pair as List<dynamic>;
    await FirebaseCrashlytics.instance.recordError(error, stack == null ? null : StackTrace.fromString(stack.toString()), fatal: true);
  }).sendPort);
  runApp(const App());
}
```
Per-event context: `setCustomKey('flavor', 'prod')`, `log('opened checkout')`, `setUserIdentifier(hash)`. Non-fatal: `recordError(e, s, reason: 'parse failed', fatal: false)`.
Setup: `dart pub global activate flutterfire_cli && flutterfire configure --project=<id> --out=lib/firebase_options_prod.dart --android-app-id=... --ios-bundle-id=...` per flavor.
Symbols: Android: Crashlytics Gradle plugin uploads mapping + native symbols (`firebaseCrashlytics { nativeSymbolUploadEnabled true }`); iOS: Crashlytics run-script phase (`FirebaseCrashlytics/run`) or `upload-symbols`; Dart obfuscated builds: `firebase crashlytics:symbols:upload --app=<APP_ID> build/symbols` (verify flag names).
Test: `FirebaseCrashlytics.instance.crash()` in a release-like build; reports appear after the next launch.

## Sentry wiring

```dart
Future<void> main() async {
  await SentryFlutter.init((o) {
    o.dsn = const String.fromEnvironment('SENTRY_DSN');          // public DSN; empty disables
    o.environment = const String.fromEnvironment('ENV', defaultValue: 'dev');
    o.release = 'myapp@${const String.fromEnvironment('APP_VERSION')}+${const String.fromEnvironment('BUILD_NUMBER')}';
    o.tracesSampleRate = 0.05;
    o.sendDefaultPii = false;
    o.beforeSend = (event, hint) => scrub(event);                  // verify signature in current major
    o.beforeBreadcrumb = (b, hint) => b?.category == 'http' ? scrubUrl(b) : b;
  }, appRunner: () => runApp(SentryWidget(child: const App())));
}
```
`SentryFlutter.init` installs the Flutter/zone/isolate hooks and native SDKs (Android/iOS) itself: do not also set manual `FlutterError.onError` unless chaining. Navigation: `navigatorObservers: [SentryNavigatorObserver()]` (go_router: add to `observers`, verify). HTTP: `Dio` addPackage `sentry_dio` or `SentryHttpClient`. Capture: `Sentry.captureException(e, stackTrace: s, withScope: (scope) => scope.setTag('feature','checkout'))`.
Symbols: `sentry_dart_plugin` configured in `pubspec.yaml`:
```yaml
sentry:
  upload_debug_symbols: true
  upload_source_maps: true      # web
  project: myapp
  org: my-org
  # auth token from SENTRY_AUTH_TOKEN env (CI secret), never in file
```
`flutter build ... --obfuscate --split-debug-info=build/symbols && dart run sentry_dart_plugin`. Release name must match `o.release`. Android: mapping via Sentry Gradle plugin (verify); iOS dSYM upload via plugin.

## Choosing

| | Crashlytics | Sentry |
|---|---|---|
| Cost | free | free tier, paid volume |
| Native + Dart | yes | yes |
| Performance traces | separate Firebase Performance | built in (spans, frames, app start) |
| Web/desktop | limited (web unsupported by Crashlytics; verify) | supported |
| Release health | crash-free users | sessions + crash-free |
| Self-host | no | yes |
| Data residency/privacy control | Google | EU/US regions or self-host |

## Scrubbing and privacy

- Remove query strings/IDs from URLs in breadcrumbs; drop request/response bodies; hash user ids.
- Truncate exception messages that may embed user data (`FormatException` with input): wrap and rethrow typed errors without payload.
- Disable screenshot/view-hierarchy attachments unless reviewed (Sentry `attachScreenshot` default off).
- Provide an opt-out toggle; honour it at runtime (`setCrashlyticsCollectionEnabled`, `Sentry.close()`).

## What to report

| Report | Do not report |
|---|---|
| Unhandled exceptions, native crashes, ANRs | expected failures (offline, 401 → login, validation) |
| Unexpected parse/contract errors (non-fatal, rate-limited) | per-keystroke validation |
| Retry exhaustion for critical flows | user-cancelled actions |
Rate-limit duplicates (same fingerprint per minute) client-side to avoid quota burn.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| No crashes appear | collection disabled in debug, app not relaunched, wrong flavor config | test release build, relaunch, check app id |
| Traces show `_kDartIsolateSnapshotInstructions` | obfuscated, symbols not uploaded | upload per build |
| Duplicate events | both manual hooks and SDK hooks | single hook owner |
| Reports from `runZonedGuarded` zone mismatch | init in different zones | `ensureInitialized` and `runApp` same zone (Sentry's `appRunner` handles it) |
| Crashlytics iOS missing native frames | dSYM not uploaded | run script/fastlane upload |
| Quota exhausted | log spam non-fatals | sample, dedupe |

## Checklist

- [ ] One reporter behind an interface; Noop in debug/tests
- [ ] Hooks installed before `runApp`; isolate errors captured
- [ ] Symbols/mappings uploaded in release CI, release names match
- [ ] PII scrubbed; consent honoured; test crash verified on a release build
