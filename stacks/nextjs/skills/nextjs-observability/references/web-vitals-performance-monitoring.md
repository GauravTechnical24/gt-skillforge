# Web Vitals, performance monitoring and build analysis in Next.js
Read when: collecting Core Web Vitals from real users in a Next.js app, analysing bundles/build output, setting performance budgets, or diagnosing slow routes/TTFB.
Targets: Next.js 16.x (Turbopack), `next/web-vitals`, `web-vitals` library (verify version), Lighthouse CI. Thresholds (p75): LCP <= 2.5 s, INP <= 200 ms, CLS <= 0.1.

## Field metrics with `useReportWebVitals`
```tsx
// app/_components/web-vitals.tsx
"use client";
import { useReportWebVitals } from "next/web-vitals";
export function WebVitals() {
  useReportWebVitals((metric) => {
    const body = JSON.stringify({ id: metric.id, name: metric.name, value: metric.value, rating: metric.rating, nav: metric.navigationType, path: location.pathname });
    (navigator.sendBeacon && navigator.sendBeacon("/api/vitals", body)) || fetch("/api/vitals", { body, method: "POST", keepalive: true });
  });
  return null;
}
// render <WebVitals /> once in the root layout
```
`/api/vitals` Route Handler: validate with a schema, rate limit, drop bots, forward to your metrics backend (or use vendor RUM / Vercel Speed Insights). Segment by route template (`/orders/[id]`, not the concrete URL), device class, connection. Use the `web-vitals/attribution` build for LCP element/INP target data (client-side import; verify bundle size impact).

## Lab checks
Lighthouse CI against `next start` on key routes with assertions (`largest-contentful-paint`, `cumulative-layout-shift`, `total-blocking-time`, `interactive`), and a stored baseline per PR. Remember lab != field: use as regression guard.

## Frequent Next.js causes and fixes
| Metric | Cause | Fix |
|---|---|---|
| TTFB high | dynamic rendering of everything, slow data | Cache Components: cache shared data, stream the rest; DB close to compute; connection pooling |
| LCP late | hero image lazy/unsized/not prioritized | `next/image` with `priority`/`fetchPriority="high"` on the LCP image only, correct `sizes`; avoid client-only hero |
| LCP late | fonts | `next/font` (self-host, subset, `display: swap`) |
| INP bad | large hydration, heavy client components | push `"use client"` down, lazy-load widgets (`next/dynamic`), split bundles, `useTransition` |
| INP bad | long handlers | yield (`scheduler.yield`), move work to server actions/workers |
| CLS | images without dimensions, late banners | `width/height` or `fill` + container ratio; reserve space; skeletons same size as content |
| Slow navigation | no prefetch / waterfalls | `<Link>` prefetch, parallel data fetching, cached shell |
| Big JS | heavy deps in client bundle | analyze; move to server; per-icon imports; remove polyfills |

## Bundle and build analysis
- Turbopack analyzer (`next experimental-analyze`: verify in 16.x docs) for module graphs and size per route; fallback `@next/bundle-analyzer` with a webpack build.
- `next build` output lists route type (static/prerendered/dynamic) and first-load JS: record in CI and diff vs main.
- `size-limit` or custom script that fails when a route's first-load JS grows > N KB.
- Check: duplicate packages (`npm ls`), server-only code leaking into client (use `server-only`), large JSON in props (serialized twice in HTML + RSC payload), unused `"use client"` at layouts.
- Image budget: AVIF/WebP via `next/image`; `images.formats`; set `minimumCacheTTL`; remote loader/CDN for scale.

## Server-side performance
Trace slow routes with OTel spans (data fetches in parallel? waterfalls?); `Promise.all` independent reads; cache expensive reads with `"use cache"`; stream with `Suspense`; avoid N+1 (dataloader/joins); connection pooling (pgbouncer/serverless drivers); keep Server Component payload small (pass IDs not big objects); compression at proxy; `after()` for non-critical work. Measure event-loop delay and memory for self-hosted Node (`--max-old-space-size` below container limit).

## Third parties
`next/script` strategies: `afterInteractive` (default), `lazyOnload`, `worker` (experimental/verify), avoid `beforeInteractive`; load analytics after consent/idle; `@next/third-parties` for GA/GTM/YouTube/Maps wrappers (verify); audit regularly.

## Dashboards and alerts
Dashboards: p75 LCP/INP/CLS by route and device; error rate; server response time by route; deploy markers. Alerts: vitals regress > 20% for a route for 24 h; error rate spikes; origin request rate jumps after deploy (cache misses).

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Vitals missing for some navigations | beacon on soft nav only reports some metrics | accept per-metric semantics; use `navigationType` |
| LCP priority applied to many images | `priority` everywhere | one LCP image per route |
| Dev measurements misleading | dev mode overhead | measure production build |
| Metrics high cardinality | raw URLs as labels | route templates |
| Bundle grows silently | no gate | CI budget |
| RUM endpoint abused | open endpoint | schema validation, rate limit, size cap |

## Checklist
- [ ] `useReportWebVitals` -> validated endpoint -> dashboard by route template
- [ ] Lighthouse CI + first-load JS budget in CI
- [ ] LCP image prioritized, fonts via `next/font`, sizes set
- [ ] Analyzer run on each major dependency change
- [ ] Alerts on vitals and error-rate regressions
