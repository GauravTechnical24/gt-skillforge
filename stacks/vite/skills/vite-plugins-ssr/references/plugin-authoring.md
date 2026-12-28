# Writing Vite plugins
Read when: authoring a Vite/Rolldown-compatible plugin, debugging plugin order or hooks, handling virtual modules, transforming code, or adding dev-server middleware/HMR.
Targets: Vite 8 (Rolldown hooks compatible with Rollup plugin API; Vite-specific hooks). Details changed in 8: see the notes at the end. Verify against vite.dev/guide/api-plugin.

## Shape
```ts
import type { Plugin } from "vite";

export function buildInfo(): Plugin {
  const virtualId = "virtual:build-info";
  const resolvedId = "\0" + virtualId;                      // \0 prefix marks virtual modules (skip other plugins)
  return {
    name: "acme:build-info",                                // prefix names; shows up in errors/inspect
    enforce: "pre",                                         // "pre" | "post" | omitted (normal)
    apply: "build",                                         // "serve" | "build" | fn(config, env)
    configResolved(config) { /* read final config */ },
    resolveId(id) { if (id === virtualId) return resolvedId; },
    load(id) { if (id === resolvedId) return `export const sha = ${JSON.stringify(process.env.GITHUB_SHA ?? "dev")};`; },
  };
}
```
Types for consumers: `declare module "virtual:build-info" { export const sha: string }` in a `.d.ts`.

## Plugin order
`alias` -> `enforce: "pre"` plugins -> Vite core plugins -> normal plugins -> Vite build plugins -> `enforce: "post"` plugins -> Vite post build plugins. Use `enforce` only when needed; check with `vite-plugin-inspect`.

## Hooks cheat sheet
| Hook | Phase | Use |
|---|---|---|
| `config(config, env)` | before resolve | return partial config to merge (defaults, defines) |
| `configResolved` | after | store resolved config |
| `configureServer(server)` | dev | add middleware (`server.middlewares.use`), watchers, WebSocket messages; return a function to run after internal middlewares |
| `transformIndexHtml(html, ctx)` | dev + build | inject tags: return `{ html, tags: [{ tag, attrs, injectTo }] }` |
| `resolveId(source, importer)` | module resolution | custom ids, aliases, virtual modules |
| `load(id)` | read module | virtual/generated content |
| `transform(code, id)` | per module | compile/transform (filter by id first) |
| `handleHotUpdate`/`hotUpdate` | dev HMR | custom HMR, trigger full reload (`ctx.server.ws.send({ type: "full-reload" })`) |
| `buildStart`/`buildEnd`/`generateBundle`/`writeBundle`/`closeBundle` | build | emit files (`this.emitFile`), manifest, post-processing |
| `renderChunk` | build | transform output chunks |
Use `createFilter` from `vite` (`@rollup/pluginutils` equivalent: verify) with `include/exclude`, and an early return for irrelevant ids (performance: transforms run for every module).

## Transform example with filter and sourcemap
```ts
import { createFilter } from "vite";
export function stripConsole(opts: { include?: string[] } = {}): Plugin {
  const filter = createFilter(opts.include ?? ["**/*.{js,ts,tsx}"], ["**/node_modules/**"]);
  return {
    name: "acme:strip-console", apply: "build",
    transform(code, id) {
      if (!filter(id) || !code.includes("console.")) return null;
      const out = code.replace(/console\.(log|debug)\([^)]*\);?/g, "");     // illustrative: use a parser (Oxc/Babel) for real code
      return { code: out, map: null };                                        // map: null = "no map"; provide real maps for real transforms
    },
  };
}
```
Prefer AST tooling over regex (Oxc `parseSync`, Babel, or `magic-string` for surgical edits with sourcemaps).

## Dev middleware and HMR
```ts
configureServer(server) {
  server.middlewares.use("/healthz", (_req, res) => { res.end("ok"); });
  server.watcher.add("content/**/*.md");
  server.watcher.on("change", (f) => { if (f.endsWith(".md")) server.ws.send({ type: "full-reload" }); });
}
```
Custom HMR events: `import.meta.hot.on("acme:update", cb)` in client code with `server.ws.send("acme:update", payload)` from the plugin.

## Virtual modules and imports of assets
Resolve to ids prefixed with `\0`; for emitted assets use `this.emitFile({ type: "asset", fileName, source })` and `import.meta.ROLLUP_FILE_URL_*`-style helpers (verify Rolldown support) or `new URL(..., import.meta.url)` patterns. Don't write to `dist` directly.

## Options and Environment API
Plugins can be per environment (client vs ssr): `applyToEnvironment(env)` hook and `this.environment` in hooks (Environment API: still stabilising in Vite 8: verify before relying on it). Use `ctx.ssr`/`options.ssr` flags in older hooks for SSR-vs-client branching.

## Vite 8 / Rolldown notes
- Module types come from extensions: non-JS -> JS conversion in `load/transform` may need `moduleType: "js"`.
- `transformWithEsbuild` -> `transformWithOxc`; `parseAst` -> `parseSync/parse`.
- Don't mutate `bundle` by assignment; use `this.emitFile`; clone with `{ ...bundle }`.
- Some Rollup hooks removed (`shouldTransformCachedModule`, `resolveImportMeta`, `renderDynamicImport`); parallel hooks run sequentially.
- `import.meta.hot.accept` takes ids, not URLs.
- Use `esmExternalRequirePlugin` for `require` of externalized ESM.
- Rolldown-native plugins (Rust) are fastest; JS plugins are the build-time bottleneck.

## Testing plugins
Unit: call hooks directly with fixtures (`await plugin.transform.call(ctx, code, id)`); integration: `build({ root: fixtureDir, plugins: [p], logLevel: "silent", build: { write: false } })` and assert output chunks; dev: `createServer` + `server.transformRequest(url)`; Vitest runs plugins as part of its Vite pipeline.

## Publishing
Name `vite-plugin-*` (or `@scope/vite-plugin-*`), ESM export with types, `peerDependencies: { vite: "^8.0.0" }` (list supported majors), keywords `vite-plugin`, README with options and framework notes, test across the supported majors, respect `apply` and `enforce`.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Plugin transforms node_modules and slows build | no filter | `createFilter` + early return |
| Virtual module not found | missing `\0` mapping or type decl | resolve/load pair; ambient module declaration |
| Hook ignored in dev | `apply: "build"` | set correctly |
| HMR full reloads | module has no accept boundary | `import.meta.hot.accept` or framework plugin |
| Wrong order with framework plugin | `enforce` misuse | inspect order; adjust |
| Sourcemaps broken | returning `map: null` after real transform | produce maps (magic-string) |
| Works with Rollup, fails with Rolldown | removed hook/semantic | check Vite 8 migration notes |

## Checklist
- [ ] Prefixed name, minimal hooks, filters, early returns
- [ ] Virtual modules typed; no direct writes to disk (emit files)
- [ ] Works in dev and build (or sets `apply`); tests with fixtures
- [ ] `peerDependencies` on supported Vite majors; Vite 8 hook changes checked
