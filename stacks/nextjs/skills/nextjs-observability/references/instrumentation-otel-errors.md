# Next.js observability: instrumentation, OpenTelemetry, error tracking
Read when: adding tracing/metrics/error reporting to a Next.js app, wiring `instrumentation.ts`, OpenTelemetry exporters, Sentry-style error capture, or correlating logs with requests.
Targets: Next.js 16.x. `instrumentation.ts` convention verified at nextjs.org/docs/app/guides/instrumentation (lastUpdated 2026-08-06). Exporter/SDK package versions: verify with `npm view`.

## instrumentation.ts
Place at project root (or `src/`), not inside `app/`. Export `register()`: called **once per server instance** at startup and must finish before requests are served. It runs in every runtime, so branch on `NEXT_RUNTIME`.
```ts
// instrumentation.ts
export async function register() {
  if (process.env.NEXT_RUNTIME === "nodejs") {
    await import("./instrumentation-node");       // heavy Node-only SDK setup lives here
  }
  if (process.env.NEXT_RUNTIME === "edge") {
    await import("./instrumentation-edge");
  }
}
```
Import side-effect packages inside `register`, not at file top. Also export `onRequestError(err, request, context)` to receive every server-side request error with route/render context (verify signature in the `instrumentation` file-convention reference for your minor):
```ts
import type { Instrumentation } from "next";
export const onRequestError: Instrumentation.onRequestError = async (err, request, context) => {
  await reportError(err as Error, { path: request.path, method: request.method, routePath: context.routePath, routeType: context.routeType, renderSource: context.renderSource });
};
```

## OpenTelemetry options
| Option | Use |
|---|---|
| `@vercel/otel` `registerOTel("my-app")` | simplest on Vercel or anywhere; configures Next-aware tracing |
| Manual Node SDK (`@opentelemetry/sdk-node`) in `instrumentation-node.ts` | full control, custom exporters, metrics, logs |
| Vendor SDK (Sentry, Datadog, New Relic, Honeycomb) | use the vendor's Next.js integration docs |
```ts
// instrumentation-node.ts (manual SDK sketch)
import { NodeSDK } from "@opentelemetry/sdk-node";
import { OTLPTraceExporter } from "@opentelemetry/exporter-trace-otlp-http";
import { resourceFromAttributes } from "@opentelemetry/resources";
import { ATTR_SERVICE_NAME } from "@opentelemetry/semantic-conventions";
new NodeSDK({
  resource: resourceFromAttributes({ [ATTR_SERVICE_NAME]: "web", "deployment.environment": process.env.NODE_ENV }),
  traceExporter: new OTLPTraceExporter(),          // reads OTEL_EXPORTER_OTLP_ENDPOINT / HEADERS env
}).start();
```
(API names move between OTel SDK majors: verify against the installed version.) Env: `OTEL_EXPORTER_OTLP_ENDPOINT`, `OTEL_EXPORTER_OTLP_HEADERS` (secret), `OTEL_SERVICE_NAME`, `OTEL_TRACES_SAMPLER=parentbased_traceidratio`, `OTEL_TRACES_SAMPLER_ARG=0.1`.
Next emits spans for rendering, route handlers, fetch, metadata and server functions (set `NEXT_OTEL_VERBOSE=1` for more detail). Add custom spans around business operations:
```ts
import { trace, SpanStatusCode } from "@opentelemetry/api";
const tracer = trace.getTracer("orders");
export async function placeOrder(input: In) {
  return tracer.startActiveSpan("order.place", async (span) => {
    try { span.setAttribute("order.items", input.items.length); return await doPlace(input); }
    catch (e) { span.recordException(e as Error); span.setStatus({ code: SpanStatusCode.ERROR }); throw e; }
    finally { span.end(); }
  });
}
```
Attributes: ids and counts, never PII/secrets/payloads.

## Error tracking
| Surface | Capture |
|---|---|
| Server render/handler/action errors | `onRequestError` or vendor SDK auto-instrumentation |
| Client render errors | `error.tsx`/`global-error.tsx` call `reportError` in an effect |
| Client uncaught/promise rejections | vendor browser SDK, `window.onerror` |
| Server Action expected failures | return values, log at `warn` with codes |
```tsx
"use client";
export default function Error({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  useEffect(() => { reportClientError(error, { digest: error.digest }); }, [error]);
  return <div role="alert"><p>Something went wrong.</p><button onClick={reset}>Try again</button></div>;
}
```
`digest` links the sanitized production message to the server log entry: log it server-side too. Upload source maps to the error tracker (`productionBrowserSourceMaps` or vendor plugin) without serving them publicly; tag releases with the git SHA (`NEXT_PUBLIC_RELEASE` or deployment id).

## Logging
Structured JSON (`pino`) on the server; one request id per request (set in `proxy.ts` as `x-request-id`, read via `headers()` in actions and handlers, attach to log context and span attributes); levels by env; redact (`authorization`, `cookie`, `password`, `token`). Don't log full form data or session ids. In serverless, log to stdout and let the platform collect; `pino` transports in worker threads can be problematic in bundled/serverless runtimes: keep to stdout (verify). Use `serverExternalPackages: ["pino"]` if bundling issues occur.

## Correlation
Propagate W3C `traceparent` on outgoing `fetch` (OTel fetch instrumentation does this); include `trace_id` in logs (pino OTel mixin: `trace.getActiveSpan()?.spanContext().traceId`); show request id on error pages for support.

## After-response work
`after(() => flushTelemetry())` (`next/server`) runs after the response is sent: use for analytics, audit logs, cache warming without delaying users. In serverless ensure the platform keeps the function alive (waitUntil semantics: verify per host).

## Health and readiness
`app/api/health/route.ts` (liveness: always 200 quickly) and `/api/ready` (checks DB/cache with timeouts); excluded from auth and proxy matcher; returns `Cache-Control: no-store`.

## Metrics worth having
Request rate/error rate/latency by route (from spans or `http.server.duration`), server action failure rate, cache hit ratio (custom counters around cached functions), DB pool saturation, memory/event-loop lag (`perf_hooks.monitorEventLoopDelay`), build/deploy markers, Core Web Vitals from the field (see the web vitals reference).

## Sampling and cost
Head sampling 5-20% in production with 100% of errors (tail sampling via a collector); drop health-check spans; limit attribute cardinality (no user ids as metric labels); retention policy; collector (OpenTelemetry Collector) in front of vendors to switch backends without redeploying.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| `register` crashes on Edge | Node-only imports at top level | gate by `NEXT_RUNTIME` and dynamic import |
| No spans in production | SDK started too late/not at all | start in `register`; confirm exporter env |
| Duplicate spans | two OTel setups (vendor + manual) | one source of truth |
| Errors without context in prod | sanitized messages | log `digest` + `onRequestError` details server-side |
| PII in traces | raw attributes | allowlist attributes; scrub in collector |
| Telemetry delays responses | awaiting flush inline | `after()` or batch exporters |

## Checklist
- [ ] `instrumentation.ts` with runtime gating; tracing exporter configured via env
- [ ] `onRequestError` + client error boundaries report with `digest`, release and request id
- [ ] Structured, redacted logs with trace/request ids
- [ ] Health/readiness endpoints; sampling and cost controls
- [ ] Source maps uploaded privately; releases tagged
