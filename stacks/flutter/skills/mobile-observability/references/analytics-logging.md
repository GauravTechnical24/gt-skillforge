# Analytics, logging, breadcrumbs and remote config

Read when: designing analytics events, adding consent, structured logging, screen tracking, remote config/feature flags, or auditing what the app sends.
Targets: `firebase_analytics`, `firebase_remote_config`, `logging` (dart.dev), PostHog/Amplitude optional (verify package APIs). Privacy: GDPR/ePrivacy, Apple ATT only when tracking across apps.

## Event catalog

Define once, typed:
```dart
sealed class AnalyticsEvent {
  const AnalyticsEvent(this.name, [this.params = const {}]);
  final String name;
  final Map<String, Object> params;
}
final class SignUpCompleted extends AnalyticsEvent { SignUpCompleted({required String method}) : super('sign_up_completed', {'method': method}); }
final class PurchaseStarted extends AnalyticsEvent { PurchaseStarted({required String sku, required int priceCents}) : super('purchase_started', {'sku': sku, 'price_cents': priceCents}); }

abstract interface class Analytics { void log(AnalyticsEvent e); void setUserId(String? id); void screen(String name); }
```
Implementations: `FirebaseAnalyticsImpl` (`logEvent(name:, parameters:)`, `setUserId`), `NoopAnalytics`, `MemoryAnalytics` for tests (assert events sent).
Naming: snake_case verbs in past tense, ≤40 chars, params ≤25 per event, string values ≤100 chars (Firebase limits: verify). Keep a spreadsheet/markdown tracking plan: event, trigger, params, owner, KPI.

## Screen tracking

go_router: `GoRouter(observers: [AnalyticsObserver(analytics)])` with route names (`name:` on `GoRoute`), not paths with ids. Log screen name once per navigation; avoid logging on rebuild. Bottom-tab changes may need manual `screen()` calls.

## Consent and privacy

| Requirement | Implementation |
|---|---|
| GDPR/ePrivacy consent | consent banner (UMP SDK / custom) before enabling collection; `FirebaseAnalytics.instance.setAnalyticsCollectionEnabled(false)` by default until consent |
| Consent mode | `setConsent(analyticsStorageConsentGranted: ..., adStorageConsentGranted: ...)` (verify) |
| iOS tracking | ATT prompt only if you track across apps/sites; `NSUserTrackingUsageDescription`; no ATT needed for first-party analytics |
| Data deletion | provide in-app delete/reset; `resetAnalyticsData()`; align with backend deletion |
| Children | disable ad IDs/analytics (COPPA/Families policy) |
| Stores | Play Data safety + App Privacy labels list every SDK data type (device IDs, usage data, crash logs) |
Never send email, phone, names, exact location, or free text typed by users as event params.

## Logging

```dart
final log = Logger('Checkout');                      // package:logging
void initLogging() {
  Logger.root.level = kReleaseMode ? Level.WARNING : Level.ALL;
  Logger.root.onRecord.listen((r) {
    debugPrint('${r.level.name} ${r.loggerName}: ${r.message}');   // not print()
    if (r.level >= Level.SEVERE) reporter.recordNonFatal(r.error ?? r.message, r.stackTrace ?? StackTrace.current);
    else if (r.level >= Level.INFO) reporter.breadcrumb(r.message, category: r.loggerName);
  });
}
```
Rules: one logger per class/feature; structured messages (`'order_failed id=$id code=$code'`); never log tokens/PII; `debugPrint` throttles long output; keep a ring buffer of the last ~200 lines attachable to bug reports (user-initiated) after scrubbing. `dart:developer` `log()` shows in DevTools Logging.

## Breadcrumbs

Navigation, taps on key actions, network summaries (`GET /orders 200 123ms`), state transitions (`auth: signedOut`), connectivity changes, app lifecycle. Cap at 100; scrub URLs.

## Remote config and flags

```dart
final rc = FirebaseRemoteConfig.instance;
await rc.setConfigSettings(RemoteConfigSettings(fetchTimeout: const Duration(seconds: 10), minimumFetchInterval: kReleaseMode ? const Duration(hours: 1) : Duration.zero));
await rc.setDefaults(const {'new_checkout': false, 'min_supported_version': '1.0.0'});
await rc.fetchAndActivate();           // after first frame, not blocking startup
```
Rules: ship safe defaults in-app; flags are read through a typed `FeatureFlags` class; kill switches for risky features; clean up stale flags each release; do not store secrets in remote config; server-validated for security-sensitive gating. Alternative providers: PostHog flags, LaunchDarkly, Unleash (verify SDK maturity).
A/B tests: Firebase A/B Testing on Remote Config; decide metric and sample size before launching.

## Dashboards and alerts

| Metric | Source | Alert |
|---|---|---|
| Crash-free users/sessions | crash tool | < 99.5 % per release |
| Funnel conversion (signup, checkout) | analytics | drop > X % vs baseline |
| API error rate / latency from client | performance traces | p95 regression |
| Update adoption | analytics `app_version` | stuck on vulnerable versions |
| Opt-in rate | consent events | sudden change = banner bug |

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Events missing in dashboard | debug view only, 24 h delay, collection disabled | DebugView (`-FIRDebugEnabled`/`adb shell setprop debug.firebase.analytics.app <pkg>`), wait |
| Duplicate screen events | observer + manual | one source |
| PII found in params | free-text values | whitelist params in the catalog |
| High cardinality params | ids as values | bucket or drop |
| Flags flicker at startup | fetch awaited vs defaults | activate on next launch, or splash-gated short timeout |
| Consent ignored on restart | state not persisted | persist and apply before SDK init |

## Checklist

- [ ] Typed event catalog + tracking plan document
- [ ] Consent gate and opt-out wired to SDK collection switches
- [ ] Logger configured per build mode; no `print`
- [ ] Flags have safe defaults and an owner/expiry
