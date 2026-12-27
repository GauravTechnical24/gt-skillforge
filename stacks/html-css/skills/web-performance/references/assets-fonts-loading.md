# Images, fonts, scripts and CSS loading
Read when: optimising asset delivery: responsive images, video, web fonts, script loading order, resource hints, critical CSS.
Targets: current evergreen browsers; AVIF/WebP/WOFF2. Check support tables for `fetchpriority`, `blocking="render"`, `loading="lazy"` on iframes (verify).

## Images
| Rule | Detail |
|---|---|
| Format | AVIF first, WebP fallback, JPEG/PNG last; SVG for icons/logos (SVGO) |
| Sizes | generate 3-5 widths; `srcset` with `w`, correct `sizes` (wrong `sizes` = oversized downloads) |
| Dimensions | always `width` + `height` (or CSS `aspect-ratio`) |
| Lazy | `loading="lazy"` + `decoding="async"` below the fold; never for LCP |
| Priority | `fetchpriority="high"` on LCP image; `low` on carousel off-screens |
| Art direction | `<picture><source media="(min-width: 48rem)" srcset="wide.avif">…` |
| Quality | AVIF q ~50-60, WebP q ~75; check visually |
| CDN | image CDN with `?w=&q=&fm=auto`, immutable cache keys |
```html
<picture>
  <source type="image/avif" srcset="a-480.avif 480w, a-960.avif 960w" sizes="(min-width: 48rem) 50vw, 100vw">
  <source type="image/webp" srcset="a-480.webp 480w, a-960.webp 960w" sizes="(min-width: 48rem) 50vw, 100vw">
  <img src="a-960.jpg" width="960" height="640" alt="…" loading="lazy" decoding="async">
</picture>
```
Background images in CSS are discovered late and cannot be lazy: use `<img>` for content images; `image-set()` for decorative ones.

## Video
`<video muted playsinline preload="metadata" poster="p.avif" width height>`; autoplay only muted and short; serve AV1/H.265+H.264 fallbacks or HLS; lazy-load below the fold (`preload="none"` + poster); never autoplay a hero video above LCP candidates without a poster.

## Fonts
```css
@font-face {
  font-family: "Inter";
  src: url("/fonts/inter-var-latin.woff2") format("woff2");
  font-weight: 100 900; font-display: swap;
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+2000-206F;
}
@font-face {                       /* metric-matched fallback cuts CLS */
  font-family: "Inter Fallback"; src: local("Arial");
  size-adjust: 107%; ascent-override: 90%; descent-override: 22%; line-gap-override: 0%;
}
body { font-family: "Inter", "Inter Fallback", system-ui, sans-serif }
```
```html
<link rel="preload" href="/fonts/inter-var-latin.woff2" as="font" type="font/woff2" crossorigin>
```
- Self-host WOFF2 (no third-party DNS/TLS cost); subset to used scripts (`pyftsubset`, Fontsource, Glyphhanger); prefer one variable font over many static weights.
- Preload at most 1-2 fonts, with `crossorigin` (required even same-origin). `font-display: optional` for non-critical decorative fonts.
- System font stack for body when brand permits: zero cost.

## Scripts
| Attribute | Behaviour | Use |
|---|---|---|
| none | blocks parser | avoid |
| `defer` | after parse, in order | app scripts |
| `async` | ASAP, unordered | independent analytics |
| `type="module"` | deferred by default | modern apps |
Import heavy, rarely-used code on interaction: `button.addEventListener("click", async () => (await import("./editor.js")).open())`. Use `<link rel="modulepreload">` for known critical modules. Don't ship polyfills your browser targets already support.

## CSS
- One or few small stylesheets; inline critical CSS only if measured (<14 KB) and automated (not hand-copied).
- Avoid `@import` in CSS (serial requests). `media` attribute on `<link>` for print/large-screen sheets so they don't block.
- Remove unused CSS (Tailwind JIT, PurgeCSS), use `content-visibility: auto` + `contain-intrinsic-size` for long pages.

## Resource hints
| Hint | When |
|---|---|
| `preconnect` | 1-3 critical cross-origin hosts you will fetch immediately |
| `dns-prefetch` | many low-priority origins |
| `preload` | late-discovered critical asset (font, hero image, critical module) |
| `prefetch` | likely next navigation resource, idle priority |
| Speculation Rules | whole-page prerender/prefetch (Chromium; verify) |
Unused preloads warn in console and waste bandwidth: audit them.

## Third parties
Inventory with owner and purpose; load via `defer`/after `load`/on interaction; use facades (YouTube lite embed, chat on click); `loading="lazy"` iframes; sandbox iframes; set `Permissions-Policy`; measure with Chrome "Third-party" insights.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Hero image slow though small | lazy-loaded or discovered via CSS | `<img fetchpriority="high">` |
| Font flashes invisible text | `block` period | `font-display: swap` + fallback metrics |
| Preloaded font downloaded twice | missing `crossorigin` | add it |
| Huge image on phone | `sizes` missing/100vw default | correct `sizes` |
| Late layout shift from font | no metric overrides | add fallback face |

## Checklist
- [ ] Every `<img>` has dimensions, correct `sizes`, alt; LCP not lazy
- [ ] Fonts: WOFF2, subset, <=2 preloads, fallback metrics
- [ ] No render-blocking scripts; no unused polyfills
- [ ] Third-party inventory exists and each is deferred
