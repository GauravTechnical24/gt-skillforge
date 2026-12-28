# Bundle size, code splitting and loading strategy for React apps
Read when: bundles are large, initial load is slow, you need code splitting/lazy loading, dependency auditing, or image/font/script loading rules for React apps.
Targets: Vite 8 (Rolldown), Next.js 16 (Turbopack), React 19.2. Budgets are starting points.

## Measure the bundle
| Tool | Command/notes |
|---|---|
| Vite | `rollup-plugin-visualizer`-compatible analyzer plugin (verify Rolldown support) or `npx vite-bundle-visualizer` (verify); `vite build --debug`? use build output sizes |
| Next.js | `next experimental-analyze` (Turbopack analyzer: verify in 16.x docs) or `@next/bundle-analyzer` with webpack builds |
| Any | `npx source-map-explorer dist/assets/*.js`, `npx size-limit`, bundlephobia/pkg-size before adding deps |
Budgets: initial JS <= ~170 KB gzip/brotli per route, per-route chunks lazy; LCP route first. Check the "what is in my entry chunk" list first: moment/lodash full builds, icon packs, charting, rich text, polyfills, duplicate React.

## Splitting
```tsx
const Chart = lazy(() => import("./Chart"));                        // component-level
<Suspense fallback={<ChartSkeleton />}><Chart data={data} /></Suspense>
```
- Route-level splitting first (router `lazy`/framework default); then heavy widgets (editors, charts, maps, PDF viewers, date pickers) loaded on visibility/interaction.
- Preload on intent: `onMouseEnter={() => import("./Chart")}` or router prefetch.
- Next: `next/dynamic(() => import(...), { ssr: false })` only for browser-only widgets (inside Client Components).
- Vendor chunking: let the bundler decide; manual `manualChunks`/`codeSplitting` only for stable long-term caching of big vendors (Vite 8 deprecates function `manualChunks` in favor of Rolldown `codeSplitting`: verify).
- Don't split tiny components (request overhead) or things always needed above the fold.

## Dependency hygiene
| Do | Avoid |
|---|---|
| Named/deep imports from tree-shakeable libs (`import { debounce } from "es-toolkit"`) | `import _ from "lodash"` / `moment` |
| Icon libs with per-icon imports (`lucide-react`) | importing whole icon sets, dynamic icon-by-name |
| `date-fns`/Temporal/`Intl` | heavy date libs with locales bundled |
| One chart/table/editor library | several overlapping |
| Native APIs (`fetch`, `Intl`, `structuredClone`, `<dialog>`) | polyfill bundles for evergreen browsers |
Run `npm ls <pkg>` for duplicates; dedupe; set `sideEffects` correctly for your own packages; check `package.json` `exports` ESM availability.

## Server Components and RSC payload
Move data transformation, markdown/syntax highlighting, and heavy libs to Server Components so they never ship; keep client islands small; avoid passing large props to client components (they are serialized into the HTML/RSC payload twice); paginate.

## Loading order
Critical path: HTML -> CSS -> LCP element. Inline nothing large; `<link rel="modulepreload">` for the entry's immediate dependencies (bundlers do it); `fetchpriority="high"` on LCP image; don't lazy-load LCP content; defer analytics. Avoid request waterfalls (lazy route chunk -> then data): start data fetching in the route loader in parallel with the chunk (router prefetch/loader).

## Images, fonts, CSS
Use responsive `srcset`/`sizes`, AVIF/WebP, explicit dimensions; self-host subset WOFF2 variable fonts with `font-display: swap`; extract/purge CSS (Tailwind JIT), avoid runtime CSS-in-JS; critical CSS handled by framework.

## Hydration strategy
Client-only SPA: smaller shell, skeletons. SSR: stream the shell, Suspense boundaries for slow data, lazy hydrate below-fold widgets (`React.lazy` inside Suspense hydrates when idle/interacted), avoid hydration of large static markup (render as server component or `dangerouslySetInnerHTML` from sanitized trusted HTML at the leaf only).

## Caching and delivery
Content-hashed filenames, `immutable` long cache; HTML `no-cache`; Brotli; HTTP/2+; CDN; keep previous deploy's assets available for sessions mid-deploy; handle chunk load errors with a one-time reload.

## Monitoring
Track bundle size in CI (size-limit/`bundlewatch`), fail on > X% growth; RUM Web Vitals by route; Lighthouse CI on key routes; alert on JS error rate for chunk-load failures.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Entry chunk huge | everything imported statically in the router | lazy routes |
| Lazy component flashes fallback each navigation | no transition/preload | preload on intent; transitions |
| `ChunkLoadError` after deploy | stale HTML referencing removed chunks | cache policy + reload-once handler |
| Duplicate React in bundle | version mismatch in deps | dedupe/alias to one copy |
| Tree-shaking ineffective | CJS dependency or side-effect imports | prefer ESM builds, import paths |
| SSR hydration warnings after lazy | different markup on client | make output deterministic |

## Checklist
- [ ] Analyzer run; top 5 contributors known
- [ ] Route-level splitting + lazy heavy widgets with preload on intent
- [ ] No heavy libs duplicated or fully imported; polyfills removed
- [ ] Budgets enforced in CI; chunk-error recovery present
- [ ] LCP resource prioritized; no loading waterfalls
