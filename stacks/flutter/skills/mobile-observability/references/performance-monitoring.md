# Performance monitoring, release health and alerting

Read when: measuring real-user performance (startup, frames, network), tracing across app and backend, setting SLOs/alerts, or monitoring a staged rollout.
Targets: Sentry performance (`tracesSampleRate`, `Sentry.startTransaction`), Firebase Performance (`firebase_performance`), Android vitals, Apple MetricKit/Xcode Organizer (verify each API).

## Metrics that matter

| Metric | Target (starting point) | Source |
|---|---|---|
| Cold start to first frame | p90 < 2 s mid-range Android | SDK app-start span, `--trace-startup` locally |
| Slow frames (>16 ms) | < 5 % ; frozen frames (>700 ms) < 0.1 % | Sentry frames, Firebase screen traces, Play vitals |
| ANR rate | < 0.47 % (Play bad-behaviour threshold; verify) | Play vitals |
| Crash-free users | ≥ 99.5 % | crash tool |
| API latency/error rate seen by client | p95 per endpoint | HTTP traces |
| Time-to-interactive per key screen | p75 < 1.5 s | custom spans |
| App size / install size | budget | CI |
| Battery/wakeups | Android vitals excessive wakeups | Play vitals, MetricKit |

## Custom spans

Sentry:
```dart
final tx = Sentry.startTransaction('checkout', 'ui.action', bindToScope: true);
try {
  final span = tx.startChild('payment.authorize');
  await pay(); await span.finish(status: const SpanStatus.ok());
  await tx.finish(status: const SpanStatus.ok());
} catch (e) { tx.throwable = e; await tx.finish(status: const SpanStatus.internalError()); rethrow; }
```
Firebase: `final t = FirebasePerformance.instance.newTrace('load_feed'); await t.start(); ...; t.putAttribute('source','cache'); await t.stop();` and `HttpMetric` for requests (automatic for `dart:io` HttpClient on mobile: verify).
Name by user journey, not function. Add attributes (cache hit, page size bucket), never user data. Sample 1-10 % in prod.

## Network tracing and backend correlation

Add a Dio/HTTP interceptor that sets `traceparent: 00-<trace-id>-<span-id>-01` (W3C) and `X-Request-Id`; log them in client breadcrumbs and backend logs so support can follow a failing request across layers. Sentry's Dio/http integrations add `sentry-trace`/`baggage` automatically (configure `tracePropagationTargets` to your API hosts only, never third parties).

## Frame and jank telemetry

`SchedulerBinding.instance.addTimingsCallback` (see the perf skill) to compute slow/frozen frame ratios per screen; send aggregates, not per-frame events. Sentry and Firebase offer built-in slow/frozen frame tracking on supported platforms (verify per platform).

## Platform vitals

| Platform | Where |
|---|---|
| Android | Play Console → Android vitals (crash, ANR, startup, rendering, battery, permission denials); `ApplicationExitInfo` for process-exit reasons (including memory-limit exits on Android 17) |
| iOS | Xcode Organizer: crashes, hangs, launch time, memory, disk writes, battery; MetricKit payloads (`MXMetricManager`) via plugin or native glue |

## Release health during rollout

1. Dashboard per release/build: crash-free users, new issues, regressions, ANR, startup p90, top errors.
2. Checkpoints: 1 h, 24 h, 72 h after each rollout step.
3. Auto-halt rule examples: crash-free users < 99 % or new fatal issue affecting > 0.5 % of sessions ⇒ halt rollout, notify.
4. Compare against the previous release at the same rollout percentage, not against 100 % cohorts.
5. After fix: confirm the issue is resolved in the next release (issue status by release in the tool).

## Alerting

| Alert | Channel | Owner |
|---|---|---|
| New fatal issue in latest release | Slack/PagerDuty (business hours or on-call per severity) | release captain |
| Crash-free below threshold | page | on-call |
| Error-rate spike on endpoint (client-observed) | backend team | |
| Startup p90 regression > 20 % | issue | mobile team |
Keep alerts few and actionable; tune quarterly.

## Privacy of telemetry

Same rules as analytics: consent, no PII in span names/attributes, regional data hosting, retention limits (30-90 days) set in the tool.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Startup trace shows 0 ms | SDK initialised after first frame | init early (but non-blocking) |
| Huge cost | 100 % trace sampling | lower; use `tracesSampler` by route |
| Cannot correlate with backend | no trace propagation | add headers, backend logs them |
| Metrics differ debug vs release | debug mode | judge only release/profile builds |
| Alert fatigue | noisy thresholds | tune, route to owners |

## Checklist

- [ ] Startup, slow/frozen frames and API latency captured for key journeys
- [ ] Trace context propagated to first-party backend only
- [ ] Per-release dashboard + halt thresholds agreed before rollout
- [ ] Sampling and retention set; no PII in telemetry
