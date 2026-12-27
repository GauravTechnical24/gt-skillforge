# Core Web Vitals diagnosis and fixes
Read when: LCP/INP/CLS fails in field data, a Lighthouse score drops, or you need a measurement plan and budgets.
Targets: CWV thresholds (good, at p75): LCP <= 2.5 s, INP <= 200 ms, CLS <= 0.1. Verify thresholds at web.dev/vitals before reporting.

## Measurement plan
| Layer | Tool | Use |
|---|---|---|
| Field (truth) | CrUX / PageSpeed Insights, Search Console CWV report, own RUM (`web-vitals` lib) | decide what to fix |
| Lab | Lighthouse, DevTools Performance (CPU 4x, Slow 4G), WebPageTest | reproduce and debug |
| CI | Lighthouse CI / `unlighthouse`, bundle-size budget | stop regressions |
```js
import { onLCP, onINP, onCLS } from "web-vitals/attribution";
const send = (m) => navigator.sendBeacon("/rum", JSON.stringify({
  name: m.name, value: m.value, id: m.id, nav: m.navigationType,
  target: m.attribution?.interactionTarget ?? m.attribution?.element ?? m.attribution?.largestShiftTarget,
}));
onLCP(send); onINP(send); onCLS(send);
```
Segment by device, route, connection. Fix the worst route at p75, not the average.

## LCP (loading)
Break down: TTFB -> resource load delay -> resource load duration -> element render delay.
| Phase slow | Fix |
|---|---|
| TTFB | CDN/edge cache HTML, reduce server work, stream, avoid redirects, `103 Early Hints` (verify host support) |
| Load delay | LCP image discoverable in HTML (not CSS background / JS-injected); `<link rel="preload" as="image" fetchpriority="high">`; no `loading="lazy"` on it |
| Load duration | right-size via `srcset`/`sizes`, AVIF/WebP, CDN, HTTP/2+ |
| Render delay | remove render-blocking CSS/JS, avoid client-only rendering of hero, no font swap gating hero text (`font-display: swap`) |
```html
<img src="/hero-800.avif" srcset="/hero-480.avif 480w, /hero-800.avif 800w, /hero-1600.avif 1600w"
     sizes="(min-width: 60rem) 60rem, 100vw" width="1600" height="900" fetchpriority="high" alt="">
```

## INP (responsiveness)
INP = worst interaction latency: input delay + processing + presentation delay.
- Find culprits: DevTools Performance "Interactions" track, `web-vitals/attribution` (`interactionTarget`, `longAnimationFrameEntries`), Long Animation Frames API (verify support).
- Break long tasks: `await scheduler.yield()` (fallback `setTimeout(0)`), move work to Web Workers, defer non-urgent work with `requestIdleCallback`, avoid synchronous layout reads after writes.
- Reduce render cost: smaller DOM (<1500 nodes typical target), `content-visibility: auto`, list virtualization, `contain`.
- Frameworks: avoid re-rendering large trees on keystroke (debounce, transitions: React `useTransition`/`useDeferredValue`), split bundles, hydrate lazily.
- Third-party scripts: load via `defer`, facade for chat/video, remove tag-manager sprawl.

## CLS (stability)
| Cause | Fix |
|---|---|
| Images/iframes without size | `width`/`height` attributes or `aspect-ratio` |
| Late fonts | `font-display: swap|optional` + `size-adjust`/`ascent-override` fallback face |
| Injected banners/ads/cookie bars | reserve `min-block-size`, overlay instead of push |
| Async content above fold | skeleton with fixed height |
| Animations moving layout | `transform` only |
Use DevTools "Layout shifts" (Performance Insights) and `PerformanceObserver({type:"layout-shift"})`; ignore shifts within 500 ms after user input (excluded by definition).

## Other vitals worth tracking
TTFB, FCP, Total Blocking Time (lab proxy for INP), JS transfer size per route, number of requests, image bytes.

## Budgets (starting points; tune per product)
| Metric | Budget |
|---|---|
| JS per route (compressed) | <= 170 KB |
| CSS | <= 50 KB |
| LCP image | <= 200 KB |
| Third-party requests | tracked, owned by a person |
Enforce with `size-limit`, `bundlesize` or the bundler's performance hints in CI.

## bfcache and navigation
Don't break back/forward cache: avoid `unload` handlers (use `pagehide`), `Cache-Control: no-store` on HTML, open WebSockets/IndexedDB transactions on hide. Test in DevTools Application > Back/forward cache. Use `<link rel="prefetch">` or Speculation Rules (`<script type="speculationrules">`, Chromium; verify) for likely next pages.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Lab 100, field poor | lab on fast machine/no third parties | throttle, use RUM |
| LCP image slow though preloaded | preload with wrong `imagesrcset`/`sizes` mismatch | match `<img>` attributes |
| INP bad only on one page | one heavy handler | profile that interaction |
| CLS only in production | ads/consent banner absent locally | test with them |
| Score regressions unnoticed | no CI gate | Lighthouse CI + budgets |

## Checklist
- [ ] RUM collecting LCP/INP/CLS with attribution
- [ ] LCP element identified per key template and prioritised
- [ ] No long tasks > 50 ms on key interactions
- [ ] Every media/embed has reserved space
- [ ] Budgets enforced in CI
