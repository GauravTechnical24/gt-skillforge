---
name: vite-plugins-ssr
description: Use to write or debug Vite plugins and add SSR to a Vite app: plugin hooks, virtual modules, HMR, middleware mode, prerendering, ssr externals and the Environment API.
---

# Vite plugins and SSR

## Quick rules
- Plugin name prefixed (`acme:thing`); smallest set of hooks; `apply` ("serve"/"build") and `enforce` only when needed; check order with `vite-plugin-inspect`.
- Filter early: `createFilter(include, exclude)` and return `null` fast in `transform`; never transform `node_modules` blindly; prefer Oxc/Babel/`magic-string` over regex; return real sourcemaps.
- Virtual modules use a `\0`-prefixed resolved id and an ambient `declare module "virtual:..."` type.
- Emit files with `this.emitFile`, never write to `dist` directly; dev middleware via `configureServer`; custom HMR with `server.ws.send` and `import.meta.hot.on`.
- Vite 8 plugin changes: module types by extension (`moduleType: "js"` when converting to JS), `transformWithOxc`, `parseSync`, no `bundle[x] =` assignment, removed hooks (`shouldTransformCachedModule`, `resolveImportMeta`, `renderDynamicImport`), `esmExternalRequirePlugin` for `require` of externals.
- Test plugins by calling hooks directly and by building a fixture with `build({ write: false })`; publish as `vite-plugin-*` with `peerDependencies` on supported Vite majors.
- Prefer a framework (React Router framework mode, TanStack Start, SvelteKit, Nuxt, Astro) over hand-rolled SSR for production.
- Hand-rolled SSR: separate client and server builds, `entry-client`/`entry-server`, dev via `createServer({ server: { middlewareMode: true }, appType: "custom" })`, production serves built output only (never the dev server).
- Server code is SSR-safe: guard browser globals (`import.meta.env.SSR`), create app/store/query client per request (no module-level user state), serialize initial state with `<` escaped.
- Use the build manifest for route-specific preload links; stream HTML; set `ssr.noExternal` for ESM-only deps that need transforming and `ssr.external` for native deps.
- Prerender (SSG) with a script that renders each route from the server bundle into the client template; generate the sitemap from the same route list.
- The Environment API is still stabilising: verify current docs before relying on it directly (frameworks use it for multiple runtimes).

## References
| File | Read when |
|---|---|
| `references/plugin-authoring.md` | hook reference, virtual modules, transforms, dev middleware/HMR, Vite 8 plugin changes, testing and publishing |
| `references/ssr-environment-api.md` | middleware-mode SSR server, production server, SSR-safe code, prerendering, Environment API |
