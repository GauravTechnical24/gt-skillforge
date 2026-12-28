---
name: nextjs-observability
description: Use to monitor Next.js 16 in production: instrumentation.ts, OpenTelemetry tracing, onRequestError and error tracking, structured logs, health checks, Web Vitals reporting, bundle and performance analysis.
---

# Next.js observability and performance monitoring

## Quick rules
- `instrumentation.ts` lives at the project root (or `src/`), exports `register()` (runs once per server instance, before requests) and optionally `onRequestError`; gate Node-only code with `process.env.NEXT_RUNTIME === "nodejs"` and dynamic `import()` inside `register`.
- Tracing: `@vercel/otel` (`registerOTel`) for the simple path or a manual OpenTelemetry Node SDK in a Node-only module; configure via `OTEL_*` env vars; head-sample 5-20% in production, keep all errors; verify SDK API names against installed versions.
- Add custom spans around business operations with ids and counts as attributes; never PII, secrets or payloads.
- Errors: report from `onRequestError`, from `error.tsx`/`global-error.tsx` (include `digest`), and via a browser SDK; upload source maps privately and tag releases with the git SHA.
- Logs: structured JSON to stdout, one request id per request (set in `proxy.ts`, reused in actions/handlers), trace id in log lines, redaction of tokens/cookies/passwords.
- `after()` for non-critical post-response work (flush telemetry, audit logs); confirm platform waitUntil semantics in serverless.
- Health: cheap `/api/health` liveness and timeout-guarded `/api/ready`, excluded from auth and the proxy matcher, `no-store`.
- Field Web Vitals via `useReportWebVitals` -> validated, rate-limited endpoint -> dashboard by route template (not raw URL); targets p75 LCP <= 2.5 s, INP <= 200 ms, CLS <= 0.1.
- Lab: Lighthouse CI on `next start`; per-route first-load JS budget in CI; analyze bundles (Turbopack analyzer or bundle analyzer; verify command in 16.x docs).
- Typical fixes: cache shared data and stream the rest for TTFB; one `priority` LCP image; `next/font`; push `"use client"` down and lazy-load widgets for INP; sized media for CLS; `next/script` strategies for third parties.
- Metrics: error and latency by route, server action failures, cache hit ratio, DB pool saturation, event-loop delay, deploy markers; alert on vitals regressions and origin spikes after deploys.
- Control telemetry cost and cardinality: sampling, dropped health spans, no user ids as labels, collector in front of vendors.
- Measure production builds, never `next dev`.

## References
| File | Read when |
|---|---|
| `references/instrumentation-otel-errors.md` | `instrumentation.ts`, OpenTelemetry setup, `onRequestError`, error tracking, logging, health checks |
| `references/web-vitals-performance-monitoring.md` | field vitals, Lighthouse CI, bundle analysis, Next-specific performance fixes, alerts |
