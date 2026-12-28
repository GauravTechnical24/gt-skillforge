# Vite 8 production build tuning
Read when: bundle is large or slow to build, chunking/caching strategy needs work, preparing deployment (SPA hosting, source maps, compression), or analysing output.
Targets: Vite 8.x with Rolldown (build) and Oxc (transform/minify), Lightning CSS minification. Option names verified from vite.dev/guide/migration; others marked (verify).

## Defaults to know (Vite 8)
| Setting | Default |
|---|---|
| `build.target` | `"baseline-widely-available"` (Chrome 111, Edge 111, Firefox 114, Safari 16.4) |
| JS minifier | Oxc minifier (`build.minify: "esbuild"` is deprecated; needs `esbuild` devDependency if used) |
| CSS minifier | Lightning CSS (`build.cssMinify: "esbuild"` to revert) |
| Bundler options | `build.rolldownOptions` (alias of old `rollupOptions`, auto-converted) |
| Chunk size warning | 500 kB (`build.chunkSizeWarningLimit`) |
| Output dir | `dist` |
`build.commonjsOptions` and `build.dynamicImportVarsOptions.warnOnError` are no-ops now. `build.target` lower than the default only with a real support requirement (adds transforms and size).

## Analyze first
```bash
npx vite build --debug             # verbose build logs
npx vite-bundle-visualizer         # treemap (verify compatibility with Rolldown output)
npx source-map-explorer dist/assets/*.js    # needs sourcemaps
```
List the top contributors; common wins: duplicated deps (`npm ls <pkg>`, `resolve.dedupe: ["react","react-dom"]`), whole-lib imports (lodash/moment/icon packs), large JSON/locales, dev-only code leaking (`import.meta.env.DEV` guards), unused polyfills.

## Code splitting
```ts
// route-level lazy loading
const Settings = lazy(() => import("./routes/Settings"));
```
| Goal | Option |
|---|---|
| Per-route chunks | dynamic `import()` (React `lazy`, router `lazy`) |
| Group vendor libs for long-term caching | Rolldown `codeSplitting` groups (replaces function-form `manualChunks`, which is deprecated; object-form `manualChunks` removed). Example shape: `build.rolldownOptions.output.codeSplitting = { groups: [{ name: "react-vendor", test: /node_modules[\\/](react|react-dom)[\\/]/ }] }` (verify against Rolldown docs for your version) |
| Prevent tiny chunks | let the bundler merge; avoid over-splitting |
| Preload hints | `build.modulePreload` (default polyfill/hints); customize `resolveDependencies` rarely |
Keep the entry chunk to what the first screen needs; lazy-load charts, editors, maps, PDF, markdown renderers.

## Caching strategy
Hashed filenames by default (`assets/[name]-[hash].js`): serve `Cache-Control: public, max-age=31536000, immutable`; `index.html` `no-cache`. Stable vendor chunks keep their hash across app deploys (separate rarely-changing libs). Keep old assets for a while after deploys (users with open tabs): handle `vite:preloadError`:
```ts
window.addEventListener("vite:preloadError", (e) => { e.preventDefault(); if (!sessionStorage.getItem("reloaded")) { sessionStorage.setItem("reloaded", "1"); location.reload(); } });
```

## Assets and CSS
Inline limit `build.assetsInlineLimit`; images processed by `vite-imagetools` or at the CDN (AVIF/WebP, `srcset`); fonts: import WOFF2 from `src`, preload critical ones in `index.html`; `build.cssCodeSplit: true` (default) loads CSS per chunk; avoid `@import` chains; Tailwind v4 emits only used classes.

## Source maps and error tracking
`build.sourcemap: "hidden"` generates maps without `//# sourceMappingURL` comments: upload to Sentry/etc. in CI (`sentryVitePlugin`) and delete from `dist` before deploy. `true` ships public maps (source exposure). Tag releases with the git SHA (`define: { __RELEASE__: JSON.stringify(process.env.GITHUB_SHA) }`).

## Build performance
Rolldown builds are much faster than Rollup/esbuild-based Vite 7 (announcement claims 10-30x vs Rollup: verify on your project). If slow: reduce plugin count (JS plugins running per module are the bottleneck), avoid Babel (React Compiler adds it via `@rolldown/plugin-babel`: expect slower builds), exclude large generated code, cache CI `node_modules` and `.vite` cache (`cacheDir`). Experimental Full Bundle Mode / `bundledDev` (8.1): opt-in only, not for production workflows without need.

## SPA hosting and preview
`vite preview` serves `dist` locally with production behaviour (not a production server). Hosting needs a history fallback to `index.html`, correct MIME for `.js` as `text/javascript`, Brotli, security headers (CSP, nosniff), `Cache-Control` as above. Multi-page: serve each HTML entry.

## Environment-specific builds
`vite build --mode staging` + `.env.staging`; the same artifact across environments needs runtime config; feature flags via a service, not `VITE_*` builds per env if avoidable.

## Browser support
Match `build.target` and browserslist-like needs to analytics data; `@vitejs/plugin-legacy` for old Safari/Chrome (verify 8.x support); check Baseline "widely available" features; test on WebKit in CI.

## Output verification
`vite preview` + Playwright smoke test; check: no `localhost` URLs, no `process.env` leftovers, source maps not public, `dist` size budget (`size-limit`), no secrets (`grep -r "sk_" dist`), `import.meta.env.DEV` code removed.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Entry chunk > 1 MB | everything imported statically | lazy routes, analyze |
| `ChunkLoadError`/preload error after deploy | old HTML cached or assets removed | no-cache HTML, keep old assets, reload handler |
| `manualChunks` ignored/warns | Vite 8 removed object form, deprecated function form | `codeSplitting` groups |
| Two copies of React | duplicated dependency | `resolve.dedupe`, fix versions |
| Build output differs from dev | CJS interop, env mode | `legacy.inconsistentCjsInterop` only as temporary shim; fix imports |
| Source maps leaked | `sourcemap: true` | `"hidden"` + upload + remove |
| Slow CI builds | cold caches/Babel | cache deps, avoid Babel when possible |

## Checklist
- [ ] Bundle analyzed; entry chunk minimal; heavy widgets lazy
- [ ] Hashed assets immutable; HTML no-cache; preload-error handler
- [ ] Hidden source maps uploaded then removed
- [ ] `build.target` kept at default unless justified
- [ ] Size budget and preview smoke test in CI
