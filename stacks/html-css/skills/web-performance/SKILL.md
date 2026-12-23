---
name: web-performance
description: Use when improving page speed and UX: Core Web Vitals, images and fonts, critical CSS, loading strategy, layout shift, caching, SEO metadata and measuring with Lighthouse.
---
# Web performance and SEO basics

## Measure first
Lighthouse (lab), PageSpeed Insights/CrUX (field), Chrome DevTools Performance and Network panels, WebPageTest. Fix the **field** metrics that fail: **LCP** (loading), **INP** (responsiveness), **CLS** (visual stability). Record before/after numbers.

## Loading
- Ship less: remove unused CSS/JS, avoid heavy libraries for small tasks, split code by route, defer non-critical scripts (`defer`/`type="module"`; `async` only for independent scripts).
- **Images**: modern formats (AVIF/WebP) with fallbacks, correct dimensions via `srcset`/`sizes`, explicit `width`/`height` (or `aspect-ratio`) to prevent shift, `loading="lazy"` for below-the-fold, **not** for the LCP image (`fetchpriority="high"` on it), `decoding="async"`.
- **Fonts**: `font-display: swap` (or `optional`), subset and self-host WOFF2, preload only the one or two critical fonts, limit weights/families; use `size-adjust` fallbacks to cut shift.
- **CSS**: inline small critical CSS or keep one small stylesheet; avoid `@import` chains; `content-visibility: auto` for long off-screen sections; use `contain` for isolated widgets.
- Resource hints: `preconnect` to critical third-party origins (few), `preload` for late-discovered critical assets, `fetchpriority` where needed.
- Third parties (analytics, chat, ads) are a top cause of regressions: audit, load after interaction/idle, or drop.

## Responsiveness (INP)
Keep main-thread tasks under ~50 ms: break up long tasks (`scheduler.yield()`/`setTimeout`), debounce handlers, avoid layout thrash (batch DOM reads/writes), move heavy work to a Web Worker, avoid giant DOMs (virtualize long lists).

## Stability (CLS)
Reserve space for images, embeds, ads and late-loading UI; animate `transform`/`opacity` only; don't insert content above existing content.

## Caching and delivery
Long-lived `Cache-Control: immutable` for hashed assets, short/validated caching for HTML, compression (Brotli), HTTP/2 or HTTP/3, CDN, `Vary` correct. Service workers only if you can maintain the update flow.

## SEO and sharing basics
Unique `<title>` and meta description per page, one `<h1>`, canonical URL, `lang` attribute, `robots` rules that do not block production by accident, `sitemap.xml`, structured data (JSON-LD) where relevant, Open Graph/Twitter tags, meaningful link text, real `<a href>` links (not click handlers), SSR/prerender for content that must be indexed, 404 pages return 404.

## Accessibility is performance for people
Semantic HTML, keyboard access, visible focus, sufficient contrast, reduced-motion support; check with axe/Lighthouse and a keyboard-only pass.

## Done
Core Web Vitals checked in the field or with a throttled lab run · LCP image prioritized · no layout shifts in the changed area · bundle/asset sizes compared before/after.
