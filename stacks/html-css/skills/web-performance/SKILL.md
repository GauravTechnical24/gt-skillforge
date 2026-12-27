---
name: web-performance
description: Use when improving page speed and UX: Core Web Vitals (LCP, INP, CLS), images, fonts, scripts, critical CSS, caching, CDN and compression, measured with Lighthouse and field data.
---

# Web performance

## Quick rules
- Measure first: field data (CrUX/PageSpeed, RUM with `web-vitals`) decides what to fix; lab (Lighthouse, DevTools, WebPageTest) reproduces. Record before/after numbers.
- Targets at p75: LCP <= 2.5 s, INP <= 200 ms, CLS <= 0.1 (verify at web.dev/vitals).
- LCP: element discoverable in initial HTML, `fetchpriority="high"`, never `loading="lazy"`, right-sized AVIF/WebP via `srcset`/`sizes`, fast TTFB (CDN, cached HTML).
- INP: tasks < 50 ms; `scheduler.yield()` or workers; avoid layout thrash; keep DOM small; defer third parties.
- CLS: width/height or `aspect-ratio` on all media; reserve space for embeds, ads and banners; metric-matched fallback fonts; animate `transform` only.
- Scripts: `defer` or `type="module"`; split by route; dynamic `import()` for rarely used code; drop unneeded polyfills.
- Fonts: self-host subset WOFF2, 1-2 preloads (with `crossorigin`), `font-display: swap`, prefer one variable font.
- CSS: small stylesheets, no `@import` chains, remove unused rules, `content-visibility: auto` for long pages.
- Caching: hashed assets `public, max-age=31536000, immutable`; HTML `no-cache` or short CDN TTL; Brotli; HTTP/2+; never share-cache private responses.
- Third parties: inventory, owner, load after interaction or idle, facades for embeds.
- Do not break bfcache (`unload` handlers, `no-store`).
- Enforce budgets in CI (JS per route, LCP image bytes, Lighthouse CI).
- SEO metadata and indexing rules: see html-seo.

## Triage table
| Symptom | First look |
|---|---|
| Slow first paint | TTFB, render-blocking CSS/JS, fonts |
| LCP late | image discovery/priority/size |
| Sluggish clicks | long tasks, hydration, handlers |
| Jumping layout | media sizes, late fonts, injected UI |
| Good lab, bad field | third parties, slow devices/networks, geography |

## References
| File | Read when |
|---|---|
| `references/core-web-vitals.md` | diagnosing LCP/INP/CLS, RUM setup, budgets, bfcache |
| `references/assets-fonts-loading.md` | images, video, fonts, script loading, resource hints, third parties |
| `references/caching-delivery.md` | Cache-Control, CDN, compression, service workers, deploy cache issues |
