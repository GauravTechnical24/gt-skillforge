# Vite 8 configuration, env variables, aliases and dev server
Read when: creating or editing `vite.config.ts`, typing env vars, setting aliases/proxy/HTTPS/HMR, handling multi-mode builds, or debugging dev-server behaviour.
Targets: Vite 8.x (8.0 2026-03-12, 8.1 2026-06-23; Rolldown + Oxc), Node 20.19+ or 22.12+ (prefer Node 24/26 LTS), ESM-only package. Facts verified against vite.dev/blog/announcing-vite8 and vite.dev/guide/migration.

## Create and baseline config
```bash
npm create vite@latest my-app -- --template react-ts
```
```ts
// vite.config.ts
import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";           // v6 for Vite 8 (Oxc refresh, no Babel); v5 also works
import tailwindcss from "@tailwindcss/vite";
import { fileURLToPath, URL } from "node:url";

export default defineConfig(({ mode, command }) => {
  const env = loadEnv(mode, process.cwd(), "");     // "" prefix: also non-VITE_ vars, for config-time use ONLY
  return {
    plugins: [react(), tailwindcss()],
    resolve: { alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) } },   // or resolve.tsconfigPaths: true (8.x; verify default/perf note)
    server: {
      port: 5173, strictPort: true,
      proxy: { "/api": { target: env.API_URL ?? "http://localhost:3000", changeOrigin: true } },
    },
    preview: { port: 4173 },
    build: { sourcemap: command === "build" ? "hidden" : false, target: "baseline-widely-available" },
    define: { __APP_VERSION__: JSON.stringify(process.env.npm_package_version) },
  };
});
```
Config can be `vite.config.ts` (ESM); a function receives `{ command: "serve"|"build", mode, isSsrBuild, isPreview }`. Config files are bundled; `import.meta.dirname` works on modern Node (use `fileURLToPath` for portability).

## Env variables and modes
| Rule | Detail |
|---|---|
| Client exposure | only vars prefixed `VITE_` are exposed via `import.meta.env.VITE_*` and are **public** (inlined in the bundle) |
| Files | `.env`, `.env.local` (git-ignored), `.env.[mode]`, `.env.[mode].local`; priority: mode-specific over base; shell vars win |
| Built-ins | `import.meta.env.MODE`, `BASE_URL`, `PROD`, `DEV`, `SSR` |
| Modes | `vite build --mode staging` loads `.env.staging`; `NODE_ENV` is separate (`production` for build) |
| Types | `src/vite-env.d.ts`: `/// <reference types="vite/client" />` + `interface ImportMetaEnv { readonly VITE_API_URL: string }` + `interface ImportMeta { readonly env: ImportMetaEnv }` |
| Secrets | never in `VITE_*`; `envPrefix` should not be widened to `""` |
Validate at startup: `const env = z.object({ VITE_API_URL: z.url() }).parse(import.meta.env)`. Per-deploy values without rebuild: load `/config.json` at runtime or template into `index.html`. HTML replacement: `%VITE_APP_TITLE%` in `index.html`.

## Aliases and TypeScript paths
Mirror in both places: tsconfig `"paths": { "@/*": ["./src/*"] }` (7.0: no `baseUrl`) and `resolve.alias` or `resolve.tsconfigPaths` (Vite 8; opt-in, small perf cost). Aliases need to be absolute paths; regex aliases for deep imports. Vitest reuses the Vite config so aliases carry over.

## Dev server
| Need | Config |
|---|---|
| API proxy (avoid CORS) | `server.proxy` with `changeOrigin`, `rewrite`, `ws: true` |
| LAN/device testing | `server.host: true` (binds all interfaces: only on trusted networks) |
| HTTPS | `server.https` options or a plugin (mkcert); required for some browser APIs |
| Behind a proxy/container | `server.allowedHosts`, `server.hmr: { host, clientPort, protocol }` |
| Files outside root | `server.fs.allow: [".."]` deliberately; `server.fs.strict` stays on |
| Slow cold start | `optimizeDeps.include` for deps discovered late; `server.warmup: { clientFiles: [...] }` |
| Browser console in terminal | `server.forwardConsole` (8.x; auto-on when a coding agent is detected) |
| Open devtools | `devtools` option (Vite Devtools, 8.x) |
Security: the dev server is for development only; `allowedHosts` blocks DNS-rebinding; don't expose it publicly; keep Vite patched (dev-server file-read advisories have occurred: verify current advisories).

## Static assets
`import logo from "./logo.svg"` (hashed URL), `?url`, `?raw`, `?inline`, `?worker`; `public/` for files that must keep their name (served at `/`); `new URL("./x.png", import.meta.url)` for runtime-resolved assets; `assetsInclude` for extra types; `build.assetsInlineLimit` (default 4 KiB). Glob imports: `import.meta.glob("./pages/*.tsx", { eager: false })` for lazy route maps.

## CSS
CSS Modules (`*.module.css`), PostCSS config auto-detected, Lightning CSS is the default minifier in 8 (`build.cssMinify`), `css.transformer: "lightningcss"` optional with `css.lightningcss` targets; Sass needs `sass`/`sass-embedded` installed; Tailwind 4 via `@tailwindcss/vite`.

## Common recipes
| Task | Recipe |
|---|---|
| Multi-page app | `build.rolldownOptions.input: { main: "index.html", admin: "admin/index.html" }` |
| Base path (subfolder deploy) | `base: "/app/"` (+ router basename) |
| Inject build info | `define` constants + `declare const __APP_VERSION__: string` |
| Conditional code | `if (import.meta.env.DEV) { ... }` is tree-shaken in prod |
| Polyfills | none by default; add only for documented target gaps |
| Legacy browsers | `@vitejs/plugin-legacy` (verify Vite 8 support) or raise support floor |
| Workers | `new Worker(new URL("./w.ts", import.meta.url), { type: "module" })` |
| WASM | `import init from "./x.wasm?init"` (works in SSR in 8) |

## Troubleshooting
| Symptom | Cause | Fix |
|---|---|---|
| `import.meta.env.X` undefined | missing `VITE_` prefix or var not loaded for mode | rename; check `.env.[mode]` |
| Alias works in dev not in tsc | tsconfig not mirrored | add `paths` |
| 504 Outdated Optimize Dep | deps re-optimized mid-session | restart; `optimizeDeps.include` |
| HMR not reconnecting in Docker | wrong host/port | `server.hmr` and port mapping |
| Blank page on subpath | wrong `base` | set `base`, router basename |
| CORS in dev only | direct API calls | proxy or server CORS config |
| Slow startup | huge dependency graph | `warmup`, `include`, trim barrel imports |
| `require is not defined` in config deps | CJS interop | import ESM entry or `createRequire` |

## Checklist
- [ ] Only `VITE_*` public values; types in `vite-env.d.ts`; validated at startup
- [ ] Aliases mirrored in tsconfig; proxy instead of CORS hacks
- [ ] `base`, multi-page inputs, `define` constants typed
- [ ] Dev server not exposed publicly; Vite on latest patch
