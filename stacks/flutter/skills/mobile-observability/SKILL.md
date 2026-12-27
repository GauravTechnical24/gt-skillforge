---
name: mobile-observability
description: Use to add crash reporting, analytics, logging, tracing, performance monitoring, remote config and release health (Crashlytics, Sentry) to a Flutter app.
---

# Observability for Flutter apps

You cannot fix what you cannot see in production. Set this up before the first public release.

## Quick rules

- Install global error hooks first thing in `main`: `FlutterError.onError`, `PlatformDispatcher.instance.onError`, plus isolate errors. Report non-fatal handled-but-unexpected errors with context.
- One crash reporter per app (Crashlytics or Sentry); hide it behind an interface (`ErrorReporter`) so features and tests never import the SDK.
- Upload symbols on every release: Dart `--split-debug-info` symbols, R8 `mapping.txt`, iOS dSYMs. Unsymbolicated traces are worthless.
- Tag every event with release, build number, flavor/environment, user id (opaque hash, never email), and breadcrumbs (navigation, network summaries).
- No PII, tokens, request bodies or card data in logs, breadcrumbs or analytics. Scrub with `beforeSend`/`beforeBreadcrumb`.
- Consent first: gate analytics and non-essential crash data on user consent where required (GDPR/ePrivacy), and keep privacy manifest and Data safety answers in sync with SDKs.
- Disable or redirect reporting in debug/dev flavors (separate project/environment) to avoid noise.
- Define a typed analytics event catalog (name, params, owner); no free-form strings at call sites.
- Sample performance traces (1-10 %); never trace everything in prod.
- Release health: watch crash-free users/sessions and ANR per release during staged rollout; alert on regression.
- Structured logging with levels; release builds log warnings and above; no `print`.
- Add a test-crash action in dev menus only (never prod).

## Decision table

| Need | Pick |
|---|---|
| Free, Firebase already used, Android/iOS native crashes | Crashlytics |
| Rich Dart context, performance tracing, session replay, web/desktop support | Sentry |
| Product analytics funnels | Firebase Analytics/GA4, PostHog, Amplitude, Mixpanel |
| Feature flags, kill switches | Firebase Remote Config, PostHog, Unleash |
| Backend correlation | W3C `traceparent` header from the app into API logs |

## References

| File | Read when |
|---|---|
| `references/crash-reporting.md` | wiring Crashlytics or Sentry, symbols upload, error hooks, scrubbing |
| `references/analytics-logging.md` | event catalog, consent, logging, breadcrumbs, remote config, dashboards |
| `references/performance-monitoring.md` | traces, frame metrics, release health, alerts, SLOs, backend correlation |
