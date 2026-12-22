---
name: vite
description: Use for Vite projects: setup, config, env vars, aliases, plugins, build optimization, Vitest, Vite 8 (Rolldown) upgrades and troubleshooting.
---

# Vite

- **Version (checked 2026-12-22):** Vite 8.x (8.0 on 2026-03-12, 8.1 on 2026-06-23). Vite 8 replaces esbuild+Rollup with the single Rolldown bundler. Needs Node 20.19+ or 22.12+ (use current LTS; Node 20 is EOL). Production targets "Baseline Widely Available" browsers by default.
- Create: `npm create vite@latest` (React: `react-ts` template); `@vitejs/plugin-react`; Tailwind v4 via `@tailwindcss/vite` (see `css-modern`).
- Config: `vite.config.ts` with `defineConfig`; aliases via `resolve.alias` mirrored in `tsconfig` `paths`; proxy API in dev (`server.proxy`) instead of CORS hacks.
- **Env vars:** only `VITE_*` are exposed to client code and are public: never secrets. Types in `vite-env.d.ts`.
- Build: `vite build` then `vite preview`; analyze bundle (e.g. rollup-plugin-visualizer-compatible tools); split routes with dynamic `import()`; keep large libs out of the entry chunk; set `build.target` only with a reason.
- Testing: Vitest matching the Vite major (see Vitest compatibility table); share `vite.config` for aliases.
- Upgrade: read the migration guide for the new major, update plugins in the same commit, run build + tests, compare bundle size. If a plugin breaks, check its Vite 8/Rolldown support before pinning older Vite.
- SPA hosting needs a history-fallback rewrite to `index.html`; set long-cache headers for hashed assets.
- Experimental `bundledDev` (8.1) is opt-in; don't enable in production workflows without need.
