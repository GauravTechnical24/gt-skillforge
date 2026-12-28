---
name: vite
description: Use for Vite 8 projects: vite.config, env vars, aliases, dev proxy, production build tuning, code splitting, source maps, SPA hosting, and upgrading to Rolldown-based Vite 8.
---

# Vite 8

Vite 8.x (8.0 on 2026-03-12, 8.1 on 2026-06-23) uses Rolldown as the single bundler, Oxc for transforms/minification, Lightning CSS for CSS minification. Needs Node 20.19+ or 22.12+ (Node 20 is EOL: prefer 24/26 LTS). ESM-only package.

## Quick rules
- Create with `npm create vite@latest`; React via `@vitejs/plugin-react` (v6 for Vite 8: Oxc refresh, no Babel); Tailwind 4 via `@tailwindcss/vite`.
- Only `VITE_*` variables reach client code and they are public: never secrets. Type them in `vite-env.d.ts`, validate at startup, use runtime config for per-deploy values.
- Mirror aliases in tsconfig `paths` and `resolve.alias` (or `resolve.tsconfigPaths`); proxy APIs with `server.proxy`, not CORS hacks.
- Dev server is development-only: don't expose it publicly; set `server.allowedHosts` when proxied; stay on the latest Vite patch.
- Use `build.rolldownOptions` (not `rollupOptions`); `esbuild` options become `oxc`; function-form `manualChunks` is deprecated in favour of Rolldown `codeSplitting`.
- Default `build.target` is `baseline-widely-available` (Chrome 111, Edge 111, Firefox 114, Safari 16.4): change only with a documented support requirement.
- Split by route with dynamic `import()`, lazy-load heavy widgets, analyze before adding libraries, dedupe React with `resolve.dedupe` if duplicated.
- Hashed assets get `immutable` long caching, `index.html` is `no-cache`; keep old assets after deploys and handle `vite:preloadError` with a one-time reload.
- `build.sourcemap: "hidden"`, upload to the error tracker, remove from the deployed output.
- SPA hosting needs a history fallback to `index.html`; `vite preview` is not a production server.
- Upgrade: read the migration guide for the new major, update plugins in the same PR, fix deprecation warnings, compare bundle size and behaviour; for big projects try `rolldown-vite` on Vite 7 first.
- Check CJS default-import interop failures; `legacy.inconsistentCjsInterop` is only a temporary shim.
- Experimental `bundledDev`/Full Bundle Mode is opt-in; keep it out of production workflows.
- Plugins/SSR: vite-plugins-ssr. Library builds: vite-library-mode. Tests: vitest-testing.

## References
| File | Read when |
|---|---|
| `references/config-env-dev-server.md` | vite.config, env vars/modes, aliases, dev server/proxy/HMR, assets, recipes |
| `references/build-optimization.md` | bundle analysis, code splitting, caching, source maps, hosting, build performance |
| `references/vite8-migration.md` | upgrading to Vite 8, option renames, plugin API changes, verification |
